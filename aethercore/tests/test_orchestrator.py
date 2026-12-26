"""Ciclo real de estado com respostas determinísticas do cliente do modelo."""
import asyncio
import base64
from pathlib import Path

import pytest

from src.agents.factory import make_agents
from src.core.memory import MemoryStore
from src.core.orchestrator import Orchestrator
from src.core.state import AgentDecision, BlackboardState, ReviewStatus, TaskStatus
from src.tools.filesystem import WorkspaceFiles
from src.tools.browser import checked_url
from src.tools.sandbox_sh import DockerSandbox
from src.training.trajectory_logger import TrajectoryLogger


class FakeLLM:
    def __init__(self, qa_reviews):
        self.qa_reviews = iter(qa_reviews)
        self.current_review = None
        self.calls = []
        self.vision_calls = 0

    async def decision(self, agent, instruction, state, profile, observations, vision_png_base64=None):
        self.calls.append(agent)
        if vision_png_base64:
            self.vision_calls += 1
        if agent == "architect":
            return AgentDecision(summary="Criar e testar uma página.", plan=[{
                "id": "landing", "description": "Página local",
                "acceptance_criteria": ["HTML presente", "testes passam", "screenshot sem erros"]}])
        if agent == "builder":
            if not any('"tool": "filesystem_write"' in item for item in observations):
                return AgentDecision(summary="Escrever página", tool_call={"name": "filesystem_write",
                                      "arguments": {"path": "index.html", "content": "<h1>Nexus 2.0</h1>"}})
            return AgentDecision(summary="Página atualizada.", artifacts=[{"path": "index.html", "description": "Página"}])
        if agent == "qa_critic":
            names = [item for item in observations if '"tool"' in item]
            if not any('"command": "pytest -q"' in item for item in names):
                return AgentDecision(summary="Rodar testes", tool_call={"name": "sandbox_test", "arguments": {"command": "pytest -q"}})
            if not any('"command": "python -m compileall ."' in item for item in names):
                return AgentDecision(summary="Compilar", tool_call={"name": "sandbox_test", "arguments": {"command": "python -m compileall ."}})
            if not any('"tool": "browser_inspect"' in item for item in names):
                return AgentDecision(summary="Inspecionar tela", tool_call={"name": "browser_inspect", "arguments": {"url": "http://127.0.0.1:8765"}})
            review = next(self.qa_reviews)
            return AgentDecision(summary="Revisão visual e técnica.", review=ReviewStatus(review),
                                 failures=["Falha de teste"] if review == "REJECTED" else [])
        raise AssertionError(agent)

    async def embed(self, text):
        return [1.0, 0.0]


class FakeSandbox:
    def __init__(self, ready=True):
        self.checkpoints = []
        self.ready = ready

    def preflight(self):
        if not self.ready:
            raise RuntimeError("Docker indisponível no teste")

    def checkpoint(self, iteration):
        self.checkpoints.append(iteration)
        return {"returncode": 0, "stdout": "checkpoint", "stderr": ""}


class FakeTools:
    def __init__(self, root, ready=True):
        self.files = WorkspaceFiles(root)
        self.sandbox = FakeSandbox(ready)
        self.root = root

    def requires_approval(self, name):
        return False

    async def call(self, name, arguments):
        if name == "filesystem_write":
            self.files.write(arguments["path"], arguments["content"])
            return "arquivo escrito"
        if name == "sandbox_test":
            return {"returncode": 0, "stdout": "OK", "stderr": ""}
        if name == "browser_inspect":
            path = self.root / "qa-screenshot.png"
            path.write_bytes(b"\x89PNG\r\n\x1a\nmock")
            return {"status": 200, "console_errors": [], "screenshot_path": str(path),
                    "screenshot_base64": base64.b64encode(path.read_bytes()).decode()}
        raise AssertionError(name)


def make_system(tmp_path, qa_reviews, max_iterations=4, ready=True):
    llm = FakeLLM(qa_reviews)
    memory = MemoryStore(tmp_path / "memory.db", vector_dim=2)
    tools = []

    def factory(task_id):
        tool = FakeTools(tmp_path / "workspace" / task_id, ready)
        tools.append(tool)
        return tool

    trajectory = TrajectoryLogger(tmp_path / "trajectories")
    runtime = Orchestrator(make_agents(llm), memory, factory, trajectory, max_iterations)
    return runtime, llm, memory, tools


def test_rejected_then_approved_with_evidence_and_saved_trajectory(tmp_path):
    runtime, llm, memory, tools = make_system(tmp_path, ["REJECTED", "APPROVED"])
    state = asyncio.run(runtime.run("Crie uma landing page local"))
    assert state.status is TaskStatus.APPROVED, state.open_issues
    assert state.iteration == 2
    assert tools[0].sandbox.checkpoints == [1, 2]
    assert llm.calls.count("architect") == 1
    assert llm.calls.count("builder") == 4
    assert llm.vision_calls == 2
    assert memory.load_state(state.task_id).status is TaskStatus.APPROVED
    assert (tmp_path / "trajectories" / f"{state.task_id}.jsonl").is_file()
    assert memory.search([1.0, 0.0])[0]["task_id"] == state.task_id
    memory.close()


def test_iteration_limit_blocks_without_trajectory(tmp_path):
    runtime, llm, memory, tools = make_system(tmp_path, ["REJECTED"] * 4)
    state = asyncio.run(runtime.run("Crie uma landing page local"))
    assert state.status is TaskStatus.BLOCKED
    assert state.iteration == 4, state.open_issues
    assert tools[0].sandbox.checkpoints == [1, 2, 3, 4]
    assert not list((tmp_path / "trajectories").glob("*.jsonl"))
    memory.close()


def test_unavailable_sandbox_blocks_before_model_call(tmp_path):
    runtime, llm, memory, tools = make_system(tmp_path, [], ready=False)
    state = asyncio.run(runtime.run("Crie uma página local"))
    assert state.status is TaskStatus.BLOCKED
    assert "Docker indisponível" in state.open_issues[0]
    assert llm.calls == []
    assert tools[0].sandbox.checkpoints == []
    assert memory.events(state.task_id)[0]["kind"] == "blocked"
    memory.close()


def test_restart_marks_running_task_interrupted(tmp_path):
    memory = MemoryStore(tmp_path / "memory.db", vector_dim=2)
    running = BlackboardState(goal="Criar página")
    completed = BlackboardState(goal="Outra tarefa", status=TaskStatus.APPROVED)
    memory.save_state(running)
    memory.save_state(completed)
    assert memory.recover_interrupted() == 1
    assert memory.recover_interrupted() == 0
    recovered = memory.load_state(running.task_id)
    assert recovered.status is TaskStatus.BLOCKED
    assert "reinício" in recovered.open_issues[0]
    assert memory.load_state(completed.task_id).status is TaskStatus.APPROVED
    assert memory.events(running.task_id)[0]["kind"] == "interrupted"
    memory.close()


def test_filesystem_blocks_escape_and_qa_shell_operators(tmp_path):
    files = WorkspaceFiles(tmp_path / "task")
    with pytest.raises(ValueError, match="fora do workspace"):
        files.write("../fora.txt", "não")
    with pytest.raises(ValueError, match="operadores"):
        DockerSandbox._arguments("pytest -q; rm -rf /", qa=True)
    assert checked_url("http://127.0.0.1:8765/index.html", local_only=True)
    with pytest.raises(ValueError, match="sandbox"):
        checked_url("http://127.0.0.1:3000/api/tasks", local_only=True)
