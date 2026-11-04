"""Desk Continue config must never phone home."""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
CONFIG = REPO / "apps" / "desk" / "continue" / "config.json"


def test_continue_telemetry_off() -> None:
    data = json.loads(CONFIG.read_text(encoding="utf-8"))
    assert data.get("ALLOW_ANONYMOUS_TELEMETRY") is False


def test_continue_points_at_local_gateway() -> None:
    data = json.loads(CONFIG.read_text(encoding="utf-8"))
    for model in data["models"]:
        assert model["apiBase"].startswith("http://127.0.0.1:") or model["apiBase"].startswith(
            "http://localhost:"
        )
        assert "openai.com" not in model["apiBase"]
        assert "anthropic.com" not in model["apiBase"]


def test_continue_no_vendor_hosts_in_file() -> None:
    text = CONFIG.read_text(encoding="utf-8").lower()
    for host in ("api.openai.com", "telemetry.continue.dev", "api.anthropic.com", "huggingface.co"):
        assert host not in text
