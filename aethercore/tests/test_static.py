import asyncio
from fastapi.testclient import TestClient
import src.main as main
from src.core import static_page
from test_orchestrator import make_system


def test_static_review_and_download(tmp_path, monkeypatch):
    runtime, llm, memory, tools = make_system(tmp_path, [])
    monkeypatch.setenv("LOCAL_VISION_MODEL", "local")
    monkeypatch.setenv("NEXUS_RUNTIME_TOKEN", "x"*40)
    monkeypatch.setattr(main, "make_runtime", lambda: runtime)
    replies = iter(['{"title":"A","intro":"B","items":["<script>"]}',
                    '{"summary":"Corrija","review":"REJECTED"}',
                    '{"title":"C","intro":"D","items":["E"]}',
                    '{"summary":"Bom","review":"APPROVED"}'])

    async def complete(*args, **kwargs):
        return next(replies)

    async def inspect(html, page):
        assert "<script>" not in html
        return b"imagem"

    llm.complete = complete
    monkeypatch.setattr(static_page, "inspect", inspect)
    state = asyncio.run(runtime.run("Crie página", static=True))
    assert state.iteration == 2 and state.status.value == "APPROVED"
    assert not tools[0].sandbox.checkpoints
    url = f"/tasks/{state.task_id}?download=true"
    with TestClient(main.app, headers={"X-Nexus-Token":"x"*40}) as client:
        assert "<h1>C</h1>" in client.get(url).text
        tools[0].files.write("index.html", "alterado")
        assert client.get(url).status_code == 409
    memory.close()
