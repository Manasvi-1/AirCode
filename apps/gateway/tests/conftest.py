"""GPU-free pytest fixtures for AirCode gateway."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Ensure customer-safe defaults before importing app modules
os.environ.setdefault("AIRCODE_PHONE_HOME", "0")
os.environ.setdefault("AIRCODE_NETWORK_MODE", "airgap")
os.environ.setdefault("AIRCODE_API_TOKEN", "test-token")
os.environ.setdefault("AIRCODE_OLLAMA_BASE", "http://127.0.0.1:11434")


@pytest.fixture()
def tmp_paths(tmp_path: Path) -> dict[str, Path]:
    audit = tmp_path / "audit.jsonl"
    rag = tmp_path / "lancedb"
    seats = tmp_path / "seats.json"
    allow = tmp_path / "allow_root"
    allow.mkdir()
    (allow / "sample.md").write_text("AirCode never phones home.\n", encoding="utf-8")
    return {"audit": audit, "rag": rag, "seats": seats, "allow": allow}


@pytest.fixture()
def client(tmp_paths: dict[str, Path], monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("AIRCODE_PHONE_HOME", "0")
    monkeypatch.setenv("AIRCODE_API_TOKEN", "test-token")
    monkeypatch.setenv("AIRCODE_OLLAMA_BASE", "http://127.0.0.1:11434")
    monkeypatch.setenv("AIRCODE_NETWORK_MODE", "airgap")
    monkeypatch.setenv("AIRCODE_AUDIT_PATH", str(tmp_paths["audit"]))
    monkeypatch.setenv("AIRCODE_RAG_PATH", str(tmp_paths["rag"]))
    monkeypatch.setenv("AIRCODE_SEATS_PATH", str(tmp_paths["seats"]))
    monkeypatch.setenv("AIRCODE_INDEX_ALLOW_ROOTS", str(tmp_paths["allow"]))

    from aircode_gateway.config import get_settings

    get_settings.cache_clear()

    from aircode_gateway.main import app

    with TestClient(app) as c:
        yield c
