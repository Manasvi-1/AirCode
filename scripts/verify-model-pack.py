#!/usr/bin/env python3
"""Verify an AirCode offline model pack (checksums + optional signature).

Never fetches network. Refuses missing files and sha256 mismatches.

Founder/CI may pass --sign to write an HMAC signature over checksums.sha256.
Customer appliances should pass --require-sig with a pinned root key.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import sys
from pathlib import Path

PLACEHOLDER = "REPLACE_AFTER_DOWNLOAD"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "models" not in data:
        raise SystemExit(f"error: invalid manifest (missing models): {path}")
    if not isinstance(data["models"], list) or not data["models"]:
        raise SystemExit(f"error: manifest models[] empty: {path}")
    return data


def resolve_weight(pack_dir: Path, model: dict) -> Path | None:
    filename = model.get("filename")
    if filename:
        return pack_dir / "weights" / filename
    # Allow flat layout: pack_dir/<filename> or pack_dir/weights/<name>
    name = model.get("name") or ""
    candidates = [
        pack_dir / "weights" / name,
        pack_dir / name,
    ]
    for c in candidates:
        if c.is_file():
            return c
    return None


def parse_checksums_file(path: Path) -> dict[str, str]:
    """Parse `sha256sum` format: '<hex>  <path>' (two spaces or space-star)."""
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            raise SystemExit(f"error: bad checksums line: {line!r}")
        digest, rel = parts
        rel = rel[1:] if rel.startswith("*") else rel
        out[rel] = digest.lower()
    return out


def hmac_digest(data: bytes, key: bytes) -> str:
    return hmac.new(key, data, hashlib.sha256).hexdigest()


def verify_hmac(payload: Path, sig: Path, key_path: Path) -> None:
    key = key_path.read_bytes().strip()
    expected = hmac_digest(payload.read_bytes(), key)
    got = sig.read_text(encoding="utf-8").strip().split()[0]
    if not hmac.compare_digest(expected, got):
        raise SystemExit("error: pack signature mismatch — refusing")


def write_checksums(pack_dir: Path, paths: list[Path]) -> Path:
    lines = []
    for p in sorted(paths, key=lambda x: x.as_posix()):
        rel = p.relative_to(pack_dir).as_posix()
        lines.append(f"{sha256_file(p)}  {rel}")
    out = pack_dir / "checksums.sha256"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def verify_pack(
    pack_dir: Path,
    *,
    allow_placeholders: bool = False,
    require_sig: bool = False,
    key: Path | None = None,
    sign: bool = False,
) -> dict:
    pack_dir = pack_dir.resolve()
    if not pack_dir.is_dir():
        raise SystemExit(f"error: pack dir not found: {pack_dir}")

    manifest_path = pack_dir / "manifest.json"
    if not manifest_path.is_file():
        # accept a single *.manifest.json copied in
        alts = sorted(pack_dir.glob("*.manifest.json"))
        if len(alts) == 1:
            manifest_path = alts[0]
        else:
            raise SystemExit(f"error: missing manifest.json in {pack_dir}")

    manifest = load_manifest(manifest_path)
    errors: list[str] = []
    checked: list[dict] = []
    weight_paths: list[Path] = []

    for model in manifest["models"]:
        name = model.get("name", "<unknown>")
        digest = (model.get("sha256") or "").strip().lower()
        path = resolve_weight(pack_dir, model)

        if digest in ("", PLACEHOLDER.lower()) or digest == PLACEHOLDER.lower():
            if allow_placeholders:
                checked.append({"name": name, "status": "placeholder", "path": str(path) if path else None})
                continue
            errors.append(f"{name}: sha256 is placeholder — refuse (use --allow-placeholders for repo manifests)")
            continue

        if path is None or not path.is_file():
            errors.append(f"{name}: missing weight file (expected under weights/)")
            continue

        got = sha256_file(path)
        if got != digest:
            errors.append(f"{name}: sha256 mismatch (manifest={digest} file={got})")
            continue

        weight_paths.append(path)
        checked.append({"name": name, "status": "ok", "path": str(path), "sha256": got})

    checksums_path = pack_dir / "checksums.sha256"
    if checksums_path.is_file() and not allow_placeholders:
        listed = parse_checksums_file(checksums_path)
        for rel, expected in listed.items():
            fpath = pack_dir / rel
            if not fpath.is_file():
                errors.append(f"checksums.sha256: missing {rel}")
                continue
            got = sha256_file(fpath)
            if got != expected:
                errors.append(f"checksums.sha256: mismatch {rel}")
        # every weight we verified should appear in checksums
        for wp in weight_paths:
            rel = wp.relative_to(pack_dir).as_posix()
            if rel not in listed:
                errors.append(f"checksums.sha256: missing entry for {rel}")

    sig_path = pack_dir / "pack.sig"
    if sign:
        if errors:
            for e in errors:
                print(f"error: {e}", file=sys.stderr)
            raise SystemExit("error: refusing to sign pack with checksum errors")
        if key is None or not key.is_file():
            raise SystemExit("error: --sign requires --key")
        if not weight_paths and not allow_placeholders:
            raise SystemExit("error: nothing to sign (no verified weights)")
        if not checksums_path.is_file():
            checksums_path = write_checksums(pack_dir, weight_paths)
        digest = hmac_digest(checksums_path.read_bytes(), key.read_bytes().strip())
        sig_path.write_text(digest + "\n", encoding="utf-8")
        print(f"signed (hmac): {sig_path}")
        return {"ok": True, "signed": True, "checked": checked, "errors": []}

    if require_sig or sig_path.is_file():
        if key is None or not key.is_file():
            raise SystemExit("error: signature present/required but --key missing")
        if not sig_path.is_file():
            raise SystemExit("error: refusing unsigned model pack (missing pack.sig)")
        if not checksums_path.is_file():
            raise SystemExit("error: missing checksums.sha256 for signature verify")
        verify_hmac(checksums_path, sig_path, key)
        print("signature ok")

    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        raise SystemExit(1)

    report = {
        "ok": True,
        "pack_id": manifest.get("pack_id"),
        "version": manifest.get("version"),
        "checked": checked,
        "errors": [],
    }
    print(json.dumps(report, indent=2))
    return report


def verify_manifest_file(manifest_path: Path, *, allow_placeholders: bool) -> dict:
    """Lint a repo manifest without a full pack directory."""
    manifest = load_manifest(manifest_path)
    errors: list[str] = []
    required_fields = ("name", "role", "license", "sha256")
    for i, model in enumerate(manifest["models"]):
        for field in required_fields:
            if not model.get(field):
                errors.append(f"models[{i}]: missing {field}")
        digest = (model.get("sha256") or "").strip()
        if digest == PLACEHOLDER:
            if not allow_placeholders:
                errors.append(f"models[{i}]: placeholder sha256 not allowed")
        elif len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest.lower()):
            errors.append(f"models[{i}]: sha256 must be 64 hex chars or {PLACEHOLDER}")
        if not model.get("ollama_tag") and not model.get("filename"):
            errors.append(f"models[{i}]: need ollama_tag and/or filename")

    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        raise SystemExit(1)

    report = {
        "ok": True,
        "manifest": str(manifest_path),
        "pack_id": manifest.get("pack_id"),
        "models": len(manifest["models"]),
        "placeholders_allowed": allow_placeholders,
    }
    print(json.dumps(report, indent=2))
    return report


def main() -> int:
    p = argparse.ArgumentParser(description="Verify AirCode model pack (offline)")
    p.add_argument("--pack-dir", type=Path, help="USB/offline pack directory")
    p.add_argument("--manifest", type=Path, help="Lint a standalone manifest JSON")
    p.add_argument(
        "--allow-placeholders",
        action="store_true",
        help="Allow REPLACE_AFTER_DOWNLOAD in manifests (repo lint only)",
    )
    p.add_argument("--require-sig", action="store_true", help="Refuse if pack.sig missing/invalid")
    p.add_argument(
        "--key",
        type=Path,
        default=Path(os.environ.get("AIRCODE_ROOT_PUBKEY", "/etc/aircode/root.pub")),
        help="HMAC/cosign root key for pack.sig",
    )
    p.add_argument("--sign", action="store_true", help="Write HMAC pack.sig (founder/CI only)")
    args = p.parse_args()

    if args.manifest and args.pack_dir:
        print("error: pass only one of --manifest / --pack-dir", file=sys.stderr)
        return 2
    if args.manifest:
        verify_manifest_file(args.manifest, allow_placeholders=args.allow_placeholders)
        return 0
    if args.pack_dir:
        verify_pack(
            args.pack_dir,
            allow_placeholders=args.allow_placeholders,
            require_sig=args.require_sig,
            key=args.key,
            sign=args.sign,
        )
        return 0

    # Default: lint all repo manifests with placeholders allowed
    root = Path(__file__).resolve().parents[1]
    packs = sorted((root / "models" / "packs").glob("*.manifest.json"))
    if not packs:
        print("error: no manifests found under models/packs/", file=sys.stderr)
        return 1
    for m in packs:
        verify_manifest_file(m, allow_placeholders=True)
    print(f"ok: linted {len(packs)} manifest(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
