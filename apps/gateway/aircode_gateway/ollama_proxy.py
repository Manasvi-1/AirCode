"""HTTP client to local Ollama only — never vendor clouds."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

import httpx

from aircode_gateway.phonehome import assert_url_allowed


class OllamaProxy:
    def __init__(
        self,
        base_url: str,
        *,
        phone_home: int,
        network_mode: str,
        timeout_s: float = 120.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.phone_home = phone_home
        self.network_mode = network_mode
        self.timeout_s = timeout_s
        assert_url_allowed(
            self.base_url,
            phone_home=phone_home,
            network_mode=network_mode,
        )

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(base_url=self.base_url, timeout=self.timeout_s)

    async def chat_completions(self, body: dict[str, Any]) -> dict[str, Any]:
        """Proxy OpenAI-compatible chat to Ollama `/v1/chat/completions`."""
        url = f"{self.base_url}/v1/chat/completions"
        assert_url_allowed(url, phone_home=self.phone_home, network_mode=self.network_mode)
        payload = {**body, "stream": False}
        async with self._client() as client:
            resp = await client.post("/v1/chat/completions", json=payload)
            resp.raise_for_status()
            return resp.json()

    async def chat_completions_stream(self, body: dict[str, Any]) -> AsyncIterator[bytes]:
        """Yield SSE/chunk bytes from Ollama streaming chat."""
        url = f"{self.base_url}/v1/chat/completions"
        assert_url_allowed(url, phone_home=self.phone_home, network_mode=self.network_mode)
        payload = {**body, "stream": True}
        async with self._client() as client:
            async with client.stream("POST", "/v1/chat/completions", json=payload) as resp:
                resp.raise_for_status()
                async for chunk in resp.aiter_bytes():
                    yield chunk

    async def embeddings(self, body: dict[str, Any]) -> dict[str, Any]:
        url = f"{self.base_url}/v1/embeddings"
        assert_url_allowed(url, phone_home=self.phone_home, network_mode=self.network_mode)
        async with self._client() as client:
            resp = await client.post("/v1/embeddings", json=body)
            resp.raise_for_status()
            return resp.json()

    async def list_models(self) -> dict[str, Any]:
        url = f"{self.base_url}/v1/models"
        assert_url_allowed(url, phone_home=self.phone_home, network_mode=self.network_mode)
        async with self._client() as client:
            resp = await client.get("/v1/models")
            resp.raise_for_status()
            return resp.json()

    async def health(self) -> bool:
        try:
            async with self._client() as client:
                resp = await client.get("/api/tags")
                return resp.status_code == 200
        except httpx.HTTPError:
            return False
