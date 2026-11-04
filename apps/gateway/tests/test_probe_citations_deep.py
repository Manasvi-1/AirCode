"""Phone-home probe, RAG citations, and /health/deep (GPU-free)."""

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


def test_health_deep(mock_client: TestClient) -> None:
    r = mock_client.get("/health/deep")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["phone_home"] == 0
    assert body["network_mode"] == "airgap"
    assert body["never_phone_home"] is True
    assert body["demo_mock"] is True
    assert body["desk_web"] is True
    assert body.get("version")


def test_phone_home_probe_all_blocked(mock_client: TestClient) -> None:
    r = mock_client.get("/admin/security/phone-home-probe", headers=AUTH)
    assert r.status_code == 200
    body = r.json()
    assert body["all_blocked"] is True
    assert body["verdict"] == "UNREJECTABLE"
    assert body["phone_home"] == 0
    assert len(body["probes"]) >= 1
    assert all(p["blocked"] for p in body["probes"])


def test_phone_home_probe_requires_auth(mock_client: TestClient) -> None:
    r = mock_client.get("/admin/security/phone-home-probe")
    assert r.status_code == 401


def test_rag_chat_includes_citations(mock_client: TestClient) -> None:
    idx = mock_client.post(
        "/v1/rag/index",
        headers=AUTH,
        json={
            "documents": [
                {"path": "policy.md", "text": "Never phone home. Customer source stays local."},
                {"path": "auth.py", "text": "def authenticate(user, password): return True"},
            ]
        },
    )
    assert idx.status_code == 200

    rag = mock_client.post(
        "/v1/rag/chat",
        headers=AUTH,
        json={"query": "phone home policy", "top_k": 3},
    )
    assert rag.status_code == 200
    body = rag.json()
    assert body.get("aircode_rag_hits", 0) >= 1
    cites = body.get("citations")
    assert isinstance(cites, list) and cites
    assert "path" in cites[0]
    assert "snippet" in cites[0]
    assert "score" in cites[0]
