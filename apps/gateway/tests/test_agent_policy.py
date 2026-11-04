"""Confirm-before-write agent policy tests."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from aircode_gateway.agent_policy import AgentPolicyError, apply_write, resolve_write_target

AUTH = {"Authorization": "Bearer test-token"}


def test_resolve_and_confirm(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    target = resolve_write_target("hello.py", allow_roots=[root], content="x=1\n")
    with pytest.raises(AgentPolicyError):
        apply_write(path=target, content="x=1\n", confirm=False)
    apply_write(path=target, content="x=1\n", confirm=True)
    assert target.read_text(encoding="utf-8") == "x=1\n"


def test_blocks_outside_root(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    outside = tmp_path / "other" / "x.py"
    with pytest.raises(AgentPolicyError):
        resolve_write_target(str(outside), allow_roots=[root], content="nope")


def test_agent_apply_endpoint(client: TestClient, tmp_paths: dict[str, Path]) -> None:
    denied = client.post(
        "/v1/agent/apply",
        headers=AUTH,
        json={"path": "fix.py", "content": "ok\n", "confirm": False},
    )
    assert denied.status_code == 400

    ok = client.post(
        "/v1/agent/apply",
        headers=AUTH,
        json={"path": "fix.py", "content": "ok\n", "confirm": True},
    )
    assert ok.status_code == 200
    written = tmp_paths["allow"] / "fix.py"
    assert written.read_text(encoding="utf-8") == "ok\n"
