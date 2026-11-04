"""v2 readiness endpoint + static gate."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient

AUTH = {"Authorization": "Bearer test-token"}
REPO = Path(__file__).resolve().parents[3]


def test_check_readiness_script() -> None:
    out = subprocess.run(
        [sys.executable, str(REPO / "scripts" / "check-readiness.py")],
        check=True,
        capture_output=True,
        text=True,
    )
    data = json.loads(out.stdout)
    assert data["ok"] is True
    assert data["version"].startswith("2.")


def test_admin_readiness(client: TestClient) -> None:
    r = client.get("/admin/readiness", headers=AUTH)
    assert r.status_code == 200
    body = r.json()
    assert body["software_complete"] is True
    assert body["checks"]["demo_script"] is True
