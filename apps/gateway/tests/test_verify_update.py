"""Offline update signature verify (HMAC bootstrap, no cosign required)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
VERIFY = REPO / "scripts" / "verify-update.py"
APPLY = REPO / "scripts" / "apply-update.sh"


def test_hmac_sign_and_verify(tmp_path: Path) -> None:
    bundle = tmp_path / "aircode-update-2026.11.04.tar"
    bundle.write_bytes(b"fake-update-payload")
    key = tmp_path / "root.hmac"
    key.write_text("test-root-key-do-not-use-in-prod\n", encoding="utf-8")
    sig = tmp_path / "aircode-update-2026.11.04.tar.sig"

    sign = subprocess.run(
        [sys.executable, str(VERIFY), "--bundle", str(bundle), "--sig", str(sig), "--key", str(key), "--sign"],
        check=True,
        capture_output=True,
        text=True,
    )
    assert "signed" in sign.stdout

    verify = subprocess.run(
        [sys.executable, str(VERIFY), "--bundle", str(bundle), "--sig", str(sig), "--key", str(key), "--mode", "hmac"],
        check=True,
        capture_output=True,
        text=True,
    )
    assert "signature ok" in verify.stdout


def test_refuses_unsigned(tmp_path: Path) -> None:
    bundle = tmp_path / "bundle.tar"
    bundle.write_bytes(b"x")
    key = tmp_path / "root.hmac"
    key.write_text("k\n", encoding="utf-8")
    bad = subprocess.run(
        [sys.executable, str(VERIFY), "--bundle", str(bundle), "--key", str(key)],
        capture_output=True,
        text=True,
    )
    assert bad.returncode == 1
    assert "unsigned" in bad.stderr.lower()


def test_refuses_tampered(tmp_path: Path) -> None:
    bundle = tmp_path / "bundle.tar"
    bundle.write_bytes(b"original")
    key = tmp_path / "root.hmac"
    key.write_text("k\n", encoding="utf-8")
    sig = tmp_path / "bundle.tar.sig"
    subprocess.run(
        [sys.executable, str(VERIFY), "--bundle", str(bundle), "--sig", str(sig), "--key", str(key), "--sign"],
        check=True,
    )
    bundle.write_bytes(b"tampered")
    bad = subprocess.run(
        [sys.executable, str(VERIFY), "--bundle", str(bundle), "--sig", str(sig), "--key", str(key), "--mode", "hmac"],
        capture_output=True,
        text=True,
    )
    assert bad.returncode == 1


def test_apply_update_dry_run(tmp_path: Path) -> None:
    bundle = tmp_path / "bundle.tar"
    bundle.write_bytes(b"payload")
    key = tmp_path / "root.hmac"
    key.write_text("k\n", encoding="utf-8")
    sig = tmp_path / "bundle.tar.sig"
    subprocess.run(
        [sys.executable, str(VERIFY), "--bundle", str(bundle), "--sig", str(sig), "--key", str(key), "--sign"],
        check=True,
    )
    env = {
        "AIRCODE_ROOT_PUBKEY": str(key),
        "AIRCODE_UPDATE_DRY_RUN": "1",
        "PATH": str(Path(sys.executable).parent) + ":/usr/bin:/bin",
    }
    # ensure python3 resolves
    import os

    env["PATH"] = os.environ.get("PATH", "/usr/bin:/bin")
    out = subprocess.run(
        ["bash", str(APPLY), str(bundle), str(sig)],
        capture_output=True,
        text=True,
        env={**os.environ, **env},
    )
    assert out.returncode == 0, out.stderr
    assert "dry-run" in out.stdout
