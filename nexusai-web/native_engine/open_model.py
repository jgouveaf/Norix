"""Ponte para um modelo aberto servido localmente pelo llama.cpp, sem nuvem."""
import base64
import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


MODEL_ID = "nexus-open-qwen3.5-4b"
RELEASES = {row["id"]: row for row in json.loads(
    (Path(__file__).resolve().parents[1] / "releases.json").read_text(encoding="utf8"))}
BASE_URL = os.environ.get("NEXUS_OPEN_MODEL_URL", "http://127.0.0.1:8003").rstrip("/")
parsed = urlparse(BASE_URL)
if parsed.scheme != "http" or parsed.hostname not in ("127.0.0.1", "localhost", "::1"):
    raise ValueError("NEXUS_OPEN_MODEL_URL precisa apontar para HTTP local.")


def _headers() -> dict[str, str]:
    return {"Authorization": "Bearer " + os.environ["NEXUS_ENGINE_TOKEN"]}


def available() -> bool:
    try:
        request = Request(BASE_URL + "/health", headers=_headers())
        with urlopen(request, timeout=1) as response:
            return response.status == 200
    except (OSError, HTTPError, URLError, KeyError):
        return False


def vision_available() -> bool:
    try:
        with urlopen(Request(BASE_URL + "/props", headers=_headers()), timeout=3) as response:
            return json.load(response).get("modalities", {}).get("vision") is True
    except (OSError, ValueError, AttributeError, KeyError):
        return False


def open_stream(messages: list[dict], max_tokens: int = 512, release: str = MODEL_ID, image=None):
    """Abre o SSE antes da resposta HTTP da NEXUS para falhar sem cobrança."""
    history = [{"role": item["role"], "content": item["content"]}
               for item in messages if item.get("role") in ("user", "assistant")
               and isinstance(item.get("content"), str)]
    if not history or history[-1]["role"] != "user":
        raise ValueError("É preciso enviar uma mensagem do usuário.")
    profile = RELEASES[release]
    if image is not None:
        if not profile.get("vision") or not isinstance(image, str) or len(image) > 2000000:
            raise ValueError("Imagem inválida")
        raw = base64.b64decode(image, validate=True)
        if not raw.startswith(b"\xff\xd8\xff") or not raw.endswith(b"\xff\xd9"):
            raise ValueError("JPEG inválido")
        history = [{"role": "user", "content": [
            {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + image}},
            {"type": "text", "text": history[-1]["content"]},
        ]}]
    system = {"role": "system", "content": profile["instruction"]}
    payload = json.dumps({"model": MODEL_ID, "messages": [system, *history],
                          "stream": True, "max_tokens": max_tokens,
                          "temperature": profile["temperature"]}, ensure_ascii=False).encode("utf-8")
    request = Request(BASE_URL + "/v1/chat/completions", data=payload, method="POST",
                      headers={**_headers(), "Content-Type": "application/json"})
    return urlopen(request, timeout=180)


def deltas(response):
    """Extrai apenas o texto final do SSE; não expõe campos internos de raciocínio."""
    with response:
        for raw in response:
            line = raw.decode("utf-8").strip()
            if not line.startswith("data: "):
                continue
            data = line[6:]
            if data == "[DONE]":
                break
            item = json.loads(data)
            if item.get("error"):
                raise RuntimeError("O modelo aberto interrompeu a geração.")
            for choice in item.get("choices", []):
                content = choice.get("delta", {}).get("content")
                if isinstance(content, str) and content:
                    yield content
                if choice.get("finish_reason") == "length":
                    raise RuntimeError("A resposta atingiu o limite de tamanho. Peça para continuar ou divida a tarefa.")
