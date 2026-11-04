"""Offline media verify helpers — call repo scripts; never network."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[3]
VERIFY_MODEL_PACK = REPO_ROOT / "scripts" / "verify-model-pack.py"
VERIFY_UPDATE = REPO_ROOT / "scripts" / "verify-update.py"


def path_allowed(target: Path, roots: list[Path]) -> bool:
    if not roots:
        return False
    resolved = target.resolve()
    for root in roots:
        try:
            resolved.relative_to(root.resolve())
            return True
        except ValueError:
            continue
    return False


def _run(cmd: list[str]) -> tuple[int, str, str]:
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode, proc.stdout, proc.stderr


def verify_model_pack(
    pack_dir: Path,
    *,
    key: Path | None = None,
    require_sig: bool = True,
    allow_placeholders: bool = False,
) -> dict[str, Any]:
    if not VERIFY_MODEL_PACK.is_file():
        return {"ok": False, "error": "verify-model-pack.py missing"}
    cmd = [sys.executable, str(VERIFY_MODEL_PACK), "--pack-dir", str(pack_dir)]
    if allow_placeholders:
        cmd.append("--allow-placeholders")
    if require_sig:
        cmd.append("--require-sig")
    if key is not None:
        cmd.extend(["--key", str(key)])
    code, out, err = _run(cmd)
    report: dict[str, Any] = {
        "ok": code == 0,
        "exit_code": code,
        "stdout": out.strip(),
        "stderr": err.strip(),
        "pack_dir": str(pack_dir),
        "require_sig": require_sig,
    }
    if code == 0:
        report["result"] = _extract_json(out) or {"ok": True, "raw": out.strip()}
    else:
        report["error"] = err.strip() or out.strip() or f"exit {code}"
    return report


def _extract_json(text: str) -> dict[str, Any] | None:
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        data = json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def verify_update_bundle(
    bundle: Path,
    *,
    sig: Path,
    key: Path,
) -> dict[str, Any]:
    if not VERIFY_UPDATE.is_file():
        return {"ok": False, "error": "verify-update.py missing"}
    cmd = [
        sys.executable,
        str(VERIFY_UPDATE),
        "--bundle",
        str(bundle),
        "--sig",
        str(sig),
        "--key",
        str(key),
        "--mode",
        "hmac",
    ]
    code, out, err = _run(cmd)
    return {
        "ok": code == 0,
        "exit_code": code,
        "stdout": out.strip(),
        "stderr": err.strip(),
        "bundle": str(bundle),
        "sig": str(sig),
        "error": None if code == 0 else (err.strip() or out.strip() or f"exit {code}"),
    }


def lint_repo_manifest(manifest: Path) -> dict[str, Any]:
    cmd = [
        sys.executable,
        str(VERIFY_MODEL_PACK),
        "--manifest",
        str(manifest),
        "--allow-placeholders",
    ]
    code, out, err = _run(cmd)
    return {
        "ok": code == 0,
        "exit_code": code,
        "stdout": out.strip(),
        "stderr": err.strip(),
        "manifest": str(manifest),
        "error": None if code == 0 else (err.strip() or out.strip()),
    }
