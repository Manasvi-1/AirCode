#!/usr/bin/env python3
"""Verify an AirCode offline update bundle.

Production appliances prefer cosign (`scripts/apply-update.sh`).
This helper supports:
  1) cosign verify-blob when `cosign` is on PATH and key is a cosign public key
  2) HMAC-SHA256 bootstrap signatures for GPU-free CI / founder dry-runs

Never fetches network. Refuses missing signature or key.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import os
import subprocess
import sys
from pathlib import Path


def hmac_digest(bundle: Path, key: bytes) -> str:
    data = bundle.read_bytes()
    return hmac.new(key, data, hashlib.sha256).hexdigest()


def verify_hmac(bundle: Path, sig: Path, key_path: Path) -> None:
    key = key_path.read_bytes().strip()
    expected = hmac_digest(bundle, key)
    got = sig.read_text(encoding="utf-8").strip().split()[0]
    if not hmac.compare_digest(expected, got):
        raise SystemExit("error: HMAC signature mismatch — refusing update")


def verify_cosign(bundle: Path, sig: Path, pubkey: Path) -> None:
    cmd = [
        "cosign",
        "verify-blob",
        "--key",
        str(pubkey),
        "--signature",
        str(sig),
        str(bundle),
    ]
    subprocess.run(cmd, check=True)


def main() -> int:
    p = argparse.ArgumentParser(description="Verify AirCode update (offline)")
    p.add_argument("--bundle", required=True, type=Path)
    p.add_argument("--sig", type=Path, default=None)
    p.add_argument(
        "--key",
        type=Path,
        default=Path(os.environ.get("AIRCODE_ROOT_PUBKEY", "/etc/aircode/root.pub")),
    )
    p.add_argument(
        "--mode",
        choices=("auto", "hmac", "cosign"),
        default=os.environ.get("AIRCODE_UPDATE_VERIFY_MODE", "auto"),
    )
    p.add_argument("--sign", action="store_true", help="Write HMAC sig (founder/CI only)")
    args = p.parse_args()

    bundle: Path = args.bundle
    sig: Path = args.sig or Path(str(bundle) + ".sig")
    key: Path = args.key

    if not bundle.is_file():
        print(f"error: bundle not found: {bundle}", file=sys.stderr)
        return 2
    if not key.is_file():
        print(f"error: pinned key not found: {key}", file=sys.stderr)
        return 1

    if args.sign:
        digest = hmac_digest(bundle, key.read_bytes().strip())
        sig.write_text(digest + "\n", encoding="utf-8")
        print(f"signed (hmac): {sig}")
        return 0

    if not sig.is_file():
        print(f"error: refusing unsigned update (missing {sig})", file=sys.stderr)
        return 1

    mode = args.mode
    if mode == "auto":
        # Heuristic: cosign keys often start with -----BEGIN; HMAC keys are raw/hex
        head = key.read_text(encoding="utf-8", errors="ignore")[:80]
        if "BEGIN" in head and shutil_which("cosign"):
            mode = "cosign"
        else:
            mode = "hmac"

    if mode == "cosign":
        verify_cosign(bundle, sig, key)
    else:
        verify_hmac(bundle, sig, key)

    print("signature ok")
    return 0


def shutil_which(cmd: str) -> bool:
    from shutil import which

    return which(cmd) is not None


if __name__ == "__main__":
    raise SystemExit(main())
