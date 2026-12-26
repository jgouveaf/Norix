"""Busca GET num SearXNG local, sem credenciais externas."""
from __future__ import annotations

import os
from urllib.parse import urlparse

import httpx


class LocalSearch:
    def __init__(self, base_url: str | None = None, transport: httpx.AsyncBaseTransport | None = None):
        self.base_url = base_url or os.environ.get("LOCAL_SEARCH_URL", "http://127.0.0.1:8080/search")
        parsed = urlparse(self.base_url)
        if parsed.scheme != "http" or parsed.hostname not in {"localhost", "127.0.0.1"} or parsed.path != "/search":
            raise ValueError("LOCAL_SEARCH_URL precisa apontar para SearXNG local.")
        self.transport = transport

    async def search(self, query: str) -> list[dict[str, str]]:
        if not query.strip() or len(query) > 300:
            raise ValueError("Busca inválida.")
        async with httpx.AsyncClient(transport=self.transport, timeout=12, trust_env=False) as client:
            response = await client.get(self.base_url, params={"q": query, "format": "json"})
            response.raise_for_status()
            payload = response.json()
        return [{"title": str(item.get("title", ""))[:200], "url": str(item.get("url", ""))[:1000],
                 "snippet": str(item.get("content", ""))[:600]} for item in payload.get("results", [])[:8]]
