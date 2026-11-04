"""Run air-gap demo harness in offline-only mode (no gateway)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

DEMO = Path(__file__).resolve().parents[1] / "airgap-demo.py"


def test_airgap_demo_offline_only() -> None:
    out = subprocess.run(
        [sys.executable, str(DEMO), "--offline-only"],
        check=True,
        capture_output=True,
        text=True,
    )
    assert "PASS" in out.stdout
