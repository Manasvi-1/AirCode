"""Gateway HTTP API tests with mocked Ollama (no GPU)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


AUTH = {"Authorization": "Bearer test-token"}


def test_health(client: TestClient) -> None:
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["phone_home"] == 0
    assert body["network_mode"] == "airgap"


def test_requires_auth(client: TestClient) -> None:
    r = client.get("/v1/models")
    assert r.status_code == 401


def test_chat_proxies_to_ollama(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    fake = {
        "id": "chatcmpl-test",
        "object": "chat.completion",
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": "use local gateway"},
                "finish_reason": "stop",
            }
        ],
    }

    async def _chat(body):  # noqa: ANN001
        return fake

    monkeypatch.setattr(client.app.state.ollama, "chat_completions", _chat)
    r = client.post(
        "/v1/chat/completions",
        headers=AUTH,
        json={
            "model": "qwen2.5-coder:14b",
            "messages": [{"role": "user", "content": "hello"}],
        },
    )
    assert r.status_code == 200
    assert r.json()["choices"][0]["message"]["content"] == "use local gateway"

    # audit line written
    audit_path = Path(client.app.state.settings.audit_path)
    lines = [json.loads(x) for x in audit_path.read_text().splitlines() if x.strip()]
    actions = [x["action"] for x in lines]
    assert "chat.completions" in actions


def test_rag_index_search(client: TestClient) -> None:
    r = client.post(
        "/v1/rag/index",
        headers=AUTH,
        json={
            "documents": [
                {"path": "policy.md", "text": "Never phone home. Air-gap by default."},
                {"path": "auth.py", "text": "def login(): pass"},
            ]
        },
    )
    assert r.status_code == 200
    assert r.json()["chunks"] >= 2

    s = client.post(
        "/v1/rag/search",
        headers=AUTH,
        json={"query": "phone home air-gap", "top_k": 3},
    )
    assert s.status_code == 200
    hits = s.json()["hits"]
    assert hits


def test_phone_home_admin(client: TestClient) -> None:
    r = client.get("/admin/phone-home", headers=AUTH)
    assert r.status_code == 200
    assert r.json()["ok"] is True


def test_embeddings_fallback_without_ollama(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    import httpx

    async def _boom(body):  # noqa: ANN001
        raise httpx.ConnectError("ollama down")

    monkeypatch.setattr(client.app.state.ollama, "embeddings", _boom)
    r = client.post(
        "/v1/embeddings",
        headers=AUTH,
        json={"model": "nomic-embed-text", "input": "AirCode"},
    )
    assert r.status_code == 200
    data = r.json()
    assert data.get("aircode_fallback") == "hash_embed"
    assert len(data["data"][0]["embedding"]) == 384


def test_settings_refuse_phone_home_in_airgap(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AIRCODE_PHONE_HOME", "1")
    monkeypatch.setenv("AIRCODE_NETWORK_MODE", "airgap")
    from aircode_gateway.config import Settings

    with pytest.raises(RuntimeError):
        Settings().assert_customer_safe()
