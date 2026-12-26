"""O cliente deve falar apenas com o endpoint local e receber JSON tipado."""
import asyncio
import json

import httpx
import pytest

from src.core.llm_client import LocalLLMClient, local_base_url


def test_public_or_remote_urls_are_rejected():
    for url in ("https://api.example.com/v1", "http://8.8.8.8/v1", "http://example.com/v1"):
        with pytest.raises(ValueError):
            local_base_url(url)
    assert local_base_url("http://127.0.0.1:8003/v1") == "http://127.0.0.1:8003/v1"


def test_decision_uses_local_json_mode_and_key(monkeypatch):
    seen = {}

    def handle(request):
        seen["url"] = str(request.url)
        seen["authorization"] = request.headers.get("Authorization")
        seen["payload"] = json.loads(request.content)
        content = json.dumps({"summary": "Plano local", "plan": [{"id": "page",
            "description": "Criar página", "acceptance_criteria": ["HTML válido"]}]})
        return httpx.Response(200, json={"choices": [{"message": {"content": content}, "finish_reason": "stop"}]})

    monkeypatch.setenv("LOCAL_LLM_API_KEY", "chave-local")
    client = LocalLLMClient(base_url="http://127.0.0.1:8003/v1", model="modelo-local",
                            transport=httpx.MockTransport(handle))
    decision = asyncio.run(client.decision("architect", "Planeje", {"goal": "teste", "graph": {"tasks": [
        {"id": "page", "description": "Criar página", "acceptance_criteria": ["HTML válido"]}]}}, "reasoning", []))
    assert decision.plan[0].id == "page"
    assert seen["url"] == "http://127.0.0.1:8003/v1/chat/completions"
    assert seen["authorization"] == "Bearer chave-local"
    assert seen["payload"]["response_format"]["type"] == "json_object"
    assert seen["payload"]["model"] == "modelo-local"
    assert "acceptance_criteria" in seen["payload"]["messages"][1]["content"]


def test_vision_requires_local_model(monkeypatch):
    monkeypatch.delenv("LOCAL_VISION_MODEL", raising=False)
    client = LocalLLMClient(base_url="http://127.0.0.1:8003/v1", model="modelo-local")
    with pytest.raises(ValueError, match="LOCAL_VISION_MODEL"):
        asyncio.run(client.decision("qa_critic", "Revise", {"goal": "teste"}, "reasoning", [], "abc"))
