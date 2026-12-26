"""A API local exige token e valida o pedido antes de abrir tarefas."""
import asyncio

from fastapi.testclient import TestClient

import src.main as main
from src.main import app
from src.tools.sandbox_sh import DockerSandbox, SandboxUnavailable


def test_health_requires_local_token(monkeypatch):
    monkeypatch.setenv("NEXUS_RUNTIME_TOKEN", "a" * 40)
    with TestClient(app) as client:
        assert client.get("/health").status_code == 403
        response = client.get("/health", headers={"X-Nexus-Token": "a" * 40})
        assert response.status_code == 200
        assert response.json()["runtime"] == "nexus-2-local-agents"
        bad = client.post("/tasks", json={"goal": "x"}, headers={"X-Nexus-Token": "a" * 40})
        assert bad.status_code == 422


def test_second_task_is_rejected_while_first_is_running(monkeypatch):
    class SlowRuntime:
        async def run(self, goal, **kwargs):
            await asyncio.sleep(0.5)

    monkeypatch.setenv("NEXUS_RUNTIME_TOKEN", "a" * 40)
    monkeypatch.setattr(main, "make_runtime", lambda: SlowRuntime())
    main.jobs.clear()
    headers = {"X-Nexus-Token": "a" * 40}
    with TestClient(app) as client:
        first = client.post("/tasks", json={"goal": "Criar página"}, headers=headers)
        second = client.post("/tasks", json={"goal": "Criar outra página"}, headers=headers)
        assert first.status_code == 202
        assert second.status_code == 409


def test_capabilities_report_real_sandbox_state(monkeypatch):
    monkeypatch.setenv("NEXUS_RUNTIME_TOKEN", "a" * 40)
    headers = {"X-Nexus-Token": "a" * 40}
    with TestClient(app) as client:
        monkeypatch.setattr(DockerSandbox, "preflight", lambda self: None)
        ready = client.get("/capabilities", headers=headers)
        assert ready.status_code == 200
        assert ready.json()["sandbox_ready"] is True

        def unavailable(self):
            raise SandboxUnavailable("Docker indisponível")

        monkeypatch.setattr(DockerSandbox, "preflight", unavailable)
        blocked = client.get("/capabilities", headers=headers)
        assert blocked.status_code == 200
        assert blocked.json() == {"sandbox_ready": False, "detail": "Docker indisponível"}
