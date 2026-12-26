"""Nexus 2.0: CLI e API local para tarefas multiagente em sandbox."""
from __future__ import annotations

import asyncio
import hmac
import os
from pathlib import Path
from uuid import uuid4

import typer
import uvicorn
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, ConfigDict, Field
from rich.console import Console

from src.agents.factory import make_agents
from src.core.llm_client import LocalLLMClient
from src.core.memory import MemoryStore
from src.core.orchestrator import Orchestrator
from src.core.state import Event
from src.tools.registry import ToolRegistry
from src.tools.sandbox_sh import DockerSandbox, SandboxUnavailable
from src.training.trajectory_logger import TrajectoryLogger


PROJECT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT / ".env", override=False)
cli = typer.Typer(help="Nexus 2.0: agentes locais com ferramentas em sandbox.")
app = FastAPI(title="Nexus 2.0 Runtime", docs_url=None, redoc_url=None)
console = Console()
subscribers: dict[str, set[asyncio.Queue]] = {}
jobs: set[asyncio.Task] = set()
_runtime: Orchestrator | None = None


def make_runtime() -> Orchestrator:
    global _runtime
    if _runtime is not None:
        return _runtime
    workspace = (PROJECT / os.environ.get("AETHERCORE_WORKSPACE", "workspace")).resolve()
    if workspace != (PROJECT / "workspace").resolve():
        raise ValueError("O workspace precisa ser a pasta isolada do Nexus 2.0.")
    db = (PROJECT / os.environ.get("AETHERCORE_DATABASE", "data/aethercore.db")).resolve()
    if not db.is_relative_to(PROJECT / "data"):
        raise ValueError("O banco precisa ficar em data/.")
    llm = LocalLLMClient()
    agents = make_agents(llm)
    memory = MemoryStore(db, int(os.environ.get("LOCAL_EMBEDDING_DIM", "768")))
    memory.recover_interrupted()
    trajectory = TrajectoryLogger(PROJECT / "data" / "trajectories")
    container = os.environ.get("AETHERCORE_SANDBOX_CONTAINER", "aethercore-sandbox")
    _runtime = Orchestrator(agents, memory,
                            lambda task_id: ToolRegistry(task_id, workspace, container),
                            trajectory, int(os.environ.get("MAX_ITERATIONS", "4")))
    return _runtime


def runtime_token() -> str:
    token = os.environ.get("NEXUS_RUNTIME_TOKEN") or os.environ.get("NEXUS_ENGINE_TOKEN", "")
    if len(token) < 32:
        raise RuntimeError("NEXUS_RUNTIME_TOKEN precisa ter pelo menos 32 caracteres.")
    return token


def authenticated(request: Request) -> None:
    supplied = request.headers.get("X-Nexus-Token", "")
    if not hmac.compare_digest(supplied, runtime_token()):
        raise HTTPException(status_code=403, detail="Acesso negado ao runtime local.")


class TaskRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    goal: str = Field(min_length=3, max_length=12000)
    research: bool = False
    static: bool = False


@app.get("/health", dependencies=[Depends(authenticated)])
async def health():
    return {"status": "ready", "runtime": "nexus-2-local-agents"}


@app.get("/capabilities", dependencies=[Depends(authenticated)])
async def capabilities():
    container = os.environ.get("AETHERCORE_SANDBOX_CONTAINER", "aethercore-sandbox")
    try:
        await asyncio.to_thread(DockerSandbox(container, "0" * 32).preflight)
    except SandboxUnavailable as exc:
        return {"sandbox_ready": False, "detail": str(exc)}
    return {"sandbox_ready": True, "detail": "Sandbox pronto para tarefas."}


def publish(event: Event) -> None:
    for queue in subscribers.get(event.task_id, set()):
        queue.put_nowait(event.model_dump(mode="json"))


@app.post("/tasks", dependencies=[Depends(authenticated)], status_code=202)
async def create_task(payload: TaskRequest):
    if any(not job.done() for job in jobs):
        raise HTTPException(status_code=409, detail="A equipe já está executando uma tarefa.")
    runtime = make_runtime()
    task_id = uuid4().hex
    job = asyncio.create_task(runtime.run(payload.goal, on_event=publish,
                                          research=payload.research, task_id=task_id, static=payload.static))
    jobs.add(job)
    job.add_done_callback(jobs.discard)
    return {"task_id": task_id, "status": "RUNNING"}


@app.get("/tasks/{task_id}", dependencies=[Depends(authenticated)])
async def get_task(task_id: str, download: bool = False):
    runtime = make_runtime()
    state = runtime.memory.load_state(task_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada.")
    if download:
        import hashlib
        from fastapi.responses import Response
        artifact = next((a for a in state.artifacts if a.path == "index.html"), None)
        if state.status.value != "APPROVED" or not artifact or not artifact.sha256:
            raise HTTPException(404, "Página aprovada indisponível.")
        content = runtime.tools_factory(state.task_id).files.read("index.html")
        if hashlib.sha256(content.encode()).hexdigest() != artifact.sha256:
            raise HTTPException(409, "Arquivo mudou após a revisão.")
        return Response(content, media_type="application/octet-stream")
    return {"state": state.model_dump(mode="json"), "events": runtime.memory.events(task_id)}


@app.websocket("/tasks/{task_id}/events")
async def task_events(socket: WebSocket, task_id: str):
    token = socket.headers.get("X-Nexus-Token", "")
    if not hmac.compare_digest(token, runtime_token()):
        await socket.close(code=1008)
        return
    await socket.accept()
    queue: asyncio.Queue = asyncio.Queue(maxsize=100)
    subscribers.setdefault(task_id, set()).add(queue)
    try:
        for event in make_runtime().memory.events(task_id):
            await socket.send_json(event)
        while True:
            await socket.send_json(await queue.get())
    except WebSocketDisconnect:
        return
    finally:
        subscribers[task_id].discard(queue)
        if not subscribers[task_id]:
            subscribers.pop(task_id, None)


@cli.command()
def run(goal: str, research: bool = typer.Option(False, help="Ativa pesquisa via SearXNG local."),
        static: bool = typer.Option(False, "--static")) -> None:
    """Executa uma tarefa e mostra as decisões da equipe."""
    colors = {"architect": "cyan", "builder": "green", "qa_critic": "yellow",
              "researcher": "blue", "orchestrator": "red", "memory": "magenta"}

    def show(event: Event) -> None:
        color = colors.get(event.agent, "white")
        console.print(f"[{color}]{event.agent}[/] [{event.kind}] {event.message}")

    state = asyncio.run(make_runtime().run(goal, on_event=show, research=research, static=static))
    console.print(f"Status: {state.status.value} | tarefa: {state.task_id}")
    if state.open_issues:
        for issue in state.open_issues:
            console.print(f"- {issue}")
    if state.status.value != "APPROVED":
        raise typer.Exit(code=1)


@cli.command()
def serve(port: int = typer.Option(8010, min=1, max=65535)) -> None:
    """Abre a API somente no loopback do computador."""
    runtime_token()
    make_runtime()
    uvicorn.run(app, host="127.0.0.1", port=port)


if __name__ == "__main__":
    cli()
