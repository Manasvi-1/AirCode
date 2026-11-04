"""Assert customer rootfs overlay never enables phone-home."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OVERLAY_ENV = ROOT / "rootfs-overlay" / "etc" / "aircode" / "phone-home.env"

DENYLIST = (
    "telemetry.continue.dev",
    "api.openai.com",
    "api.anthropic.com",
    "control.cursor.sh",
    "huggingface.co",
    "sentry.io",
)


def test_phone_home_env_is_zero() -> None:
    text = OVERLAY_ENV.read_text(encoding="utf-8")
    assert "PHONE_HOME=0" in text
    assert "AIRCODE_PHONE_HOME=0" in text
    assert "PHONE_HOME=1" not in text


def test_overlay_has_no_denylist_endpoints() -> None:
    overlay = ROOT / "rootfs-overlay"
    for path in overlay.rglob("*"):
        if path.is_file():
            blob = path.read_text(encoding="utf-8", errors="ignore").lower()
            for host in DENYLIST:
                assert host not in blob, f"{host} found in {path}"
