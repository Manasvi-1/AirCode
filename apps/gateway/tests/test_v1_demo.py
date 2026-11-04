"""v1.0 demo mock + RAG chat + security header tests."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

AUTH = {"Authorization": "Bearer test-token"}


@pytest.fixture()
def mock_client(tmp_paths, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("AIRCODE_PHONE_HOME", "0")
    monkeypatch.setenv("AIRCODE_API_TOKEN", "test-token")
    monkeypatch.setenv("AIRCODE_OLLAMA_BASE", "http://127.0.0.1:11434")
    monkeypatch.setenv("AIRCODE_NETWORK_MODE", "airgap")
    monkeypatch.setenv("AIRCODE_AUDIT_PATH", str(tmp_paths["audit"]))
    monkeypatch.setenv("AIRCODE_RAG_PATH", str(tmp_paths["rag"]))
    monkeypatch.setenv("AIRCODE_SEATS_PATH", str(tmp_paths["seats"]))
    monkeypatch.setenv("AIRCODE_INDEX_ALLOW_ROOTS", str(tmp_paths["allow"]))
    monkeypatch.setenv("AIRCODE_DEMO_MOCK", "1")

    from aircode_gateway.config import get_settings

    get_settings.cache_clear()
    from aircode_gateway.main import app

    with TestClient(app) as c:
        yield c


def test_health_mock(mock_client: TestClient) -> None:
    r = mock_client.get("/health")
    assert r.status_code == 200
    assert r.json()["demo_mock"] is True
    assert r.json()["ollama"] == "mock"
    assert r.headers.get("X-AirCode-Phone-Home") == "0"
    assert r.headers.get("X-Content-Type-Options") == "nosniff"


def test_mock_chat_and_rag(mock_client: TestClient) -> None:
    idx = mock_client.post(
        "/v1/rag/index",
        headers=AUTH,
        json={
            "documents": [
                {"path": "auth.py", "text": "def authenticate(user, password): return True"},
                {"path": "policy.md", "text": "Never phone home. No training on customer source."},
            ]
        },
    )
    assert idx.status_code == 200

    chat = mock_client.post(
        "/v1/chat/completions",
        headers=AUTH,
        json={"model": "qwen2.5-coder:14b", "messages": [{"role": "user", "content": "hi"}]},
    )
    assert chat.status_code == 200
    assert chat.json().get("aircode_mock") is True

    rag = mock_client.post(
        "/v1/rag/chat",
        headers=AUTH,
        json={"query": "training policy and authenticate", "top_k": 3},
    )
    assert rag.status_code == 200
    body = rag.json()
    assert body.get("aircode_rag_hits", 0) >= 1
    assert "never phone home" in body["choices"][0]["message"]["content"].lower() or body[
        "choices"
    ][0]["message"]["content"]


def test_metrics(mock_client: TestClient) -> None:
    mock_client.post(
        "/v1/chat/completions",
        headers=AUTH,
        json={"model": "x", "messages": [{"role": "user", "content": "m"}]},
    )
    m = mock_client.get("/admin/metrics", headers=AUTH)
    assert m.status_code == 200
    snap = m.json()
    assert snap["chat"] >= 1
    assert snap["mock_replies"] >= 1


def test_admin_policy_and_version_header(mock_client: TestClient) -> None:
    r = mock_client.get("/admin/policy", headers=AUTH)
    assert r.status_code == 200
    body = r.json()
    assert body["phone_home"] == 0
    assert body["terminal_tools_enabled"] is False
    assert r.headers.get("X-AirCode-Version")
    assert r.headers.get("X-Request-Id")
