"""Admin offline model-pack / update verify (GPU-free)."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

AUTH = {"Authorization": "Bearer test-token"}


def _hmac_sign_bundle(bundle: Path, key: Path, sig: Path) -> None:
    import hashlib
    import hmac

    digest = hmac.new(key.read_bytes().strip(), bundle.read_bytes(), hashlib.sha256).hexdigest()
    sig.write_text(digest + "\n", encoding="utf-8")


def test_model_pack_verify_signed_ok(client: TestClient, tmp_paths: dict[str, Path]) -> None:
    root = tmp_paths["allow"]
    pack = root / "usb-pack"
    weights = pack / "weights"
    weights.mkdir(parents=True)
    blob = weights / "toy.bin"
    blob.write_bytes(b"aircode-toy-weights")
    import hashlib

    digest = hashlib.sha256(blob.read_bytes()).hexdigest()
    manifest = {
        "pack_id": "toy-pack",
        "version": "0.0.1",
        "models": [
            {
                "name": "toy.bin",
                "role": "code",
                "license": "test",
                "filename": "toy.bin",
                "sha256": digest,
            }
        ],
    }
    (pack / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (pack / "checksums.sha256").write_text(f"{digest}  weights/toy.bin\n", encoding="utf-8")
    key = root / "root.hmac"
    key.write_text("test-media-key\n", encoding="utf-8")
    # sign via script helper
    import subprocess
    import sys

    from aircode_gateway.offline_media import VERIFY_MODEL_PACK

    subprocess.run(
        [
            sys.executable,
            str(VERIFY_MODEL_PACK),
            "--pack-dir",
            str(pack),
            "--key",
            str(key),
            "--sign",
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    r = client.post(
        "/admin/model-packs/verify",
        headers=AUTH,
        json={
            "pack_dir": str(pack),
            "key_path": str(key),
            "require_sig": True,
            "dry_apply": True,
        },
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["ok"] is True
    assert body["apply"]["mode"] == "dry-run"


def test_model_pack_verify_refuses_outside_allowlist(client: TestClient, tmp_path: Path) -> None:
    outside = tmp_path / "outside-pack"
    outside.mkdir()
    r = client.post(
        "/admin/model-packs/verify",
        headers=AUTH,
        json={"pack_dir": str(outside), "key_path": str(outside / "k"), "require_sig": True},
    )
    assert r.status_code == 403


def test_update_verify_signed_ok(client: TestClient, tmp_paths: dict[str, Path]) -> None:
    root = tmp_paths["allow"]
    bundle = root / "aircode-update.tar"
    bundle.write_bytes(b"fake-update-bundle")
    key = root / "root.hmac"
    key.write_text("update-key\n", encoding="utf-8")
    sig = root / "aircode-update.tar.sig"
    _hmac_sign_bundle(bundle, key, sig)

    r = client.post(
        "/admin/updates/verify",
        headers=AUTH,
        json={
            "bundle_path": str(bundle),
            "sig_path": str(sig),
            "key_path": str(key),
            "dry_apply": True,
        },
    )
    assert r.status_code == 200, r.text
    assert r.json()["ok"] is True
    assert r.json()["apply"]["installed"] is False


def test_update_verify_refuses_unsigned(client: TestClient, tmp_paths: dict[str, Path]) -> None:
    root = tmp_paths["allow"]
    bundle = root / "unsigned.tar"
    bundle.write_bytes(b"x")
    key = root / "root.hmac"
    key.write_text("k\n", encoding="utf-8")
    r = client.post(
        "/admin/updates/verify",
        headers=AUTH,
        json={"bundle_path": str(bundle), "key_path": str(key)},
    )
    assert r.status_code == 400
    assert "unsigned" in r.text.lower() or "missing" in r.text.lower()


def test_admin_models_includes_manifest_lint(client: TestClient) -> None:
    r = client.get("/admin/models", headers=AUTH)
    assert r.status_code == 200
    body = r.json()
    assert body["weights_in_git"] is False
    assert "media_allow_roots" in body
