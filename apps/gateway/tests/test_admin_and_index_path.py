"""Admin seats/network/models + index-path tests."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

AUTH = {"Authorization": "Bearer test-token"}


def test_admin_status(client: TestClient) -> None:
    r = client.get("/admin/status", headers=AUTH)
    assert r.status_code == 200
    body = r.json()
    assert body["phone_home"] == 0
    assert body["network_mode"] == "airgap"


def test_admin_network(client: TestClient) -> None:
    r = client.get("/admin/network", headers=AUTH)
    assert r.status_code == 200
    assert r.json()["mode"] == "airgap"


def test_admin_models_manifest(client: TestClient) -> None:
    r = client.get("/admin/models", headers=AUTH)
    assert r.status_code == 200
    body = r.json()
    assert body["weights_in_git"] is False


def test_seats_lifecycle(client: TestClient) -> None:
    created = client.post(
        "/admin/seats",
        headers=AUTH,
        json={"name": "Ada", "role": "developer"},
    )
    assert created.status_code == 200
    seat_id = created.json()["id"]
    listed = client.get("/admin/seats", headers=AUTH)
    assert listed.status_code == 200
    assert listed.json()["active"] >= 1
    deact = client.post(f"/admin/seats/{seat_id}/deactivate", headers=AUTH)
    assert deact.status_code == 200
    assert deact.json()["ok"] is True


def test_index_path_allowlisted(client: TestClient, tmp_paths: dict[str, Path]) -> None:
    r = client.post(
        "/v1/rag/index-path",
        headers=AUTH,
        json={"path": str(tmp_paths["allow"])},
    )
    assert r.status_code == 200
    assert r.json()["documents"] >= 1
    assert r.json()["chunks"] >= 1


def test_index_path_denied_outside_allowlist(client: TestClient, tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "x.md").write_text("nope\n", encoding="utf-8")
    r = client.post(
        "/v1/rag/index-path",
        headers=AUTH,
        json={"path": str(outside)},
    )
    assert r.status_code == 403


def test_chat_stream(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    async def _stream(body):  # noqa: ANN001
        yield b'data: {"choices":[{"delta":{"content":"hi"}}]}\n\n'
        yield b"data: [DONE]\n\n"

    monkeypatch.setattr(client.app.state.ollama, "chat_completions_stream", _stream)
    r = client.post(
        "/v1/chat/completions",
        headers=AUTH,
        json={
            "model": "qwen2.5-coder:14b",
            "messages": [{"role": "user", "content": "hi"}],
            "stream": True,
        },
    )
    assert r.status_code == 200
    assert b"[DONE]" in r.content
