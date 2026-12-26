"""Grafo finito architect -> builder -> QA com evidência e pausa."""
from __future__ import annotations

import asyncio
import os
from collections.abc import Callable
from pathlib import Path

from src.agents.base_agent import AgentRun, ApprovalRequired
from src.core.state import BlackboardState, Event, ReviewStatus, TaskGraph, TaskStatus


class Orchestrator:
    def __init__(self, agents: dict, memory, tools_factory: Callable, trajectories,
                 max_iterations: int = 4):
        if not 1 <= max_iterations <= 4:
            raise ValueError("MAX_ITERATIONS deve ficar entre 1 e 4.")
        self.agents = agents
        self.memory = memory
        self.tools_factory = tools_factory
        self.trajectories = trajectories
        self.max_iterations = max_iterations

    @staticmethod
    def _qa_evidence(run: AgentRun) -> list[str]:
        failures: list[str] = []
        tests = [call for call in run.calls if call["name"] == "sandbox_test"]
        browser = [call["result"] for call in run.calls if call["name"] == "browser_inspect"]
        if not tests or any(not isinstance(item["result"], dict) or item["result"].get("returncode") != 0 for item in tests):
            failures.append("Testes automatizados não passaram ou não foram executados.")
        commands = [str(item["arguments"].get("command", "")) for item in tests]
        if not any("pytest" in command or "npm run test" in command for command in commands):
            failures.append("QA não executou a suíte de testes.")
        if not any("compileall" in command or "npm run build" in command for command in commands):
            failures.append("QA não verificou o build ou a compilação.")
        if not browser:
            failures.append("Screenshot e console não foram inspecionados.")
        else:
            result = browser[-1]
            if (not isinstance(result, dict) or result.get("status") != 200
                    or result.get("console_errors") or not Path(str(result.get("screenshot_path", ""))).is_file()):
                failures.append("Página, screenshot ou console com falha.")
        if not run.vision_observed:
            failures.append("Screenshot não foi analisado pelo modelo visual local.")
        return failures

    async def run(self, goal: str, on_event: Callable[[Event], None] | None = None,
                  research: bool = False, task_id: str | None = None, static: bool = False) -> BlackboardState:
        state = BlackboardState(goal=goal, **({"task_id": task_id} if task_id else {}))
        tools = self.tools_factory(state.task_id)
        calls: list[dict] = []
        observations: list[str] = []
        messages = [{"role": "user", "content": goal}]

        def emit(agent: str, kind: str, message: str) -> None:
            event = Event(task_id=state.task_id, agent=agent, kind=kind,
                          message=message[:4000], iteration=state.iteration)
            self.memory.add_event(event)
            if on_event:
                on_event(event)

        self.memory.save_state(state)
        try:
            if static:
                from src.core.static_page import create_page
                if research:
                    raise ValueError("Pesquisa indisponível no modo estático.")
                await create_page(self, state, tools, emit)
                self.memory.save_state(state)
                return state
            await asyncio.to_thread(tools.sandbox.preflight)
            if os.environ.get("LOCAL_EMBEDDING_MODEL"):
                try:
                    vector = await self.agents["architect"].llm.embed(goal)
                    recalled = self.memory.search(vector, limit=3)
                    observations.extend(f"Memória aprovada anterior: {item['text']}" for item in recalled)
                    if recalled:
                        emit("memory", "recall", f"{len(recalled)} fatos locais recuperados.")
                except Exception as exc:
                    emit("memory", "semantic_unavailable", f"Busca vetorial indisponível: {type(exc).__name__}")
            architect = await self.agents["architect"].run(state, tools, incoming=observations, max_tools=0)
            if not architect.decision.plan:
                state.status = TaskStatus.BLOCKED
                state.open_issues.append("O architect não definiu critérios de aceite.")
                emit("architect", "blocked", state.open_issues[-1])
                self.memory.save_state(state)
                return state
            state.graph = TaskGraph(tasks=architect.decision.plan)
            state.decisions.append(architect.decision.summary)
            messages.append({"role": "architect", "content": architect.decision.summary})
            emit("architect", "plan", architect.decision.summary)

            if research:
                researcher = await self.agents["researcher"].run(state, tools, max_tools=4)
                observations.extend(researcher.observations)
                calls.extend(researcher.calls)
                state.decisions.append(researcher.decision.summary)
                emit("researcher", "findings", researcher.decision.summary)

            for iteration in range(1, self.max_iterations + 1):
                state.iteration = iteration
                checkpoint = await asyncio.to_thread(tools.sandbox.checkpoint, iteration)
                if checkpoint.get("returncode") != 0:
                    state.status = TaskStatus.BLOCKED
                    state.open_issues.append("Git checkpoint falhou: " + str(checkpoint.get("stderr", ""))[:300])
                    emit("builder", "blocked", state.open_issues[-1])
                    break
                emit("builder", "checkpoint", f"checkpoint: iter-{iteration}")
                builder = await self.agents["builder"].run(state, tools, incoming=state.open_issues, max_tools=8)
                calls.extend(builder.calls)
                observations.extend(builder.observations)
                state.artifacts.extend(builder.decision.artifacts)
                state.decisions.append(builder.decision.summary)
                messages.append({"role": "builder", "content": builder.decision.summary})
                emit("builder", "result", builder.decision.summary)
                qa = await self.agents["qa_critic"].run(state, tools, incoming=builder.observations, max_tools=5)
                calls.extend(qa.calls)
                observations.extend(qa.observations)
                failures = self._qa_evidence(qa)
                failures.extend(qa.decision.failures)
                state.last_review = ReviewStatus.REJECTED if failures else qa.decision.review
                messages.append({"role": "qa_critic", "content": qa.decision.summary})
                if state.last_review is ReviewStatus.APPROVED:
                    state.status = TaskStatus.APPROVED
                    state.open_issues.clear()
                    for subtask in state.graph.tasks:
                        subtask.done = True
                    emit("qa_critic", "approved", qa.decision.summary)
                    break
                state.open_issues = failures or qa.decision.open_issues or ["QA rejeitou sem detalhar a falha."]
                emit("qa_critic", "rejected", "; ".join(state.open_issues))
                self.memory.save_state(state)
            else:
                state.status = TaskStatus.BLOCKED
                emit("orchestrator", "blocked", "Limite de iterações atingido.")
        except ApprovalRequired as exc:
            state.status = TaskStatus.WAITING_APPROVAL
            state.open_issues.append(str(exc))
            emit("orchestrator", "approval_required", str(exc))
        except Exception as exc:
            state.status = TaskStatus.BLOCKED
            state.open_issues.append(f"{type(exc).__name__}: {str(exc)[:500]}")
            emit("orchestrator", "blocked", state.open_issues[-1])
        self.memory.save_state(state)
        if state.status is TaskStatus.APPROVED:
            try:
                self.trajectories.save(state, messages, calls, observations)
            except OSError as exc:
                state.status = TaskStatus.BLOCKED
                state.open_issues.append(f"Não foi possível salvar a trajetória: {type(exc).__name__}")
                emit("orchestrator", "blocked", state.open_issues[-1])
                self.memory.save_state(state)
                return state
            # Memória semântica só é atualizada quando o servidor local fornece embeddings.
            llm = self.agents["architect"].llm
            try:
                vector = await llm.embed(state.goal + "\n" + "\n".join(state.decisions[-3:]))
                self.memory.add_fact(state.task_id, state.goal[:2000], vector)
            except Exception as exc:
                emit("memory", "semantic_unavailable", f"Memória vetorial não atualizada: {type(exc).__name__}")
        return state
