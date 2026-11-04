"""GPU-free model-pack verify: fake fixture, checksum, signature, tamper refuse."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
VERIFY = REPO / "scripts" / "verify-model-pack.py"
FETCH = REPO / "scripts" / "fetch-model-pack.sh"
MANIFEST = REPO / "models" / "packs" / "qwen25-coder-14b.manifest.json"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _write_fake_pack(tmp: Path, *, omit_weight: bool = False) -> Path:
    pack = tmp / "aircode-model-pack-fixture"
    weights = pack / "weights"
    weights.mkdir(parents=True)
    code_bytes = b"fake-qwen-weight-v1"
    embed_bytes = b"fake-nomic-weight-v1"
    code_name = "qwen2.5-coder-14b-q5_k_m.gguf"
    embed_name = "nomic-embed-text.gguf"
    if not omit_weight:
        (weights / code_name).write_bytes(code_bytes)
    (weights / embed_name).write_bytes(embed_bytes)

    manifest = {
        "pack_id": "fixture-pack",
        "version": "test",
        "audience": "customer_offline",
        "models": [
            {
                "name": "qwen2.5-coder:14b",
                "ollama_tag": "qwen2.5-coder:14b",
                "role": "code_chat_completions",
                "filename": code_name,
                "format": "gguf",
                "license": "Apache-2.0",
                "license_class": "apache_style",
                "redistributable": "check_before_ship",
                "sha256": _sha256(code_bytes),
            },
            {
                "name": "nomic-embed-text",
                "ollama_tag": "nomic-embed-text",
                "role": "embeddings",
                "filename": embed_name,
                "format": "gguf",
                "license": "verify upstream",
                "license_class": "verify_upstream",
                "redistributable": "check_before_ship",
                "sha256": _sha256(embed_bytes),
            },
        ],
    }
    (pack / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    lines = []
    if not omit_weight:
        lines.append(f"{_sha256(code_bytes)}  weights/{code_name}")
    lines.append(f"{_sha256(embed_bytes)}  weights/{embed_name}")
    (pack / "checksums.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return pack


def test_repo_manifest_lint_allows_placeholders() -> None:
    out = subprocess.run(
        [sys.executable, str(VERIFY), "--manifest", str(MANIFEST), "--allow-placeholders"],
        check=True,
        capture_output=True,
        text=True,
    )
    assert '"ok": true' in out.stdout.lower() or '"ok": true' in out.stdout


def test_default_lints_repo_packs() -> None:
    out = subprocess.run(
        [sys.executable, str(VERIFY)],
        check=True,
        capture_output=True,
        text=True,
    )
    assert "ok: linted" in out.stdout


def test_sign_and_verify_fixture(tmp_path: Path) -> None:
    pack = _write_fake_pack(tmp_path)
    key = tmp_path / "root.hmac"
    key.write_text("test-model-pack-key\n", encoding="utf-8")

    sign = subprocess.run(
        [
            sys.executable,
            str(VERIFY),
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
    assert "signed" in sign.stdout
    assert (pack / "pack.sig").is_file()

    verify = subprocess.run(
        [
            sys.executable,
            str(VERIFY),
            "--pack-dir",
            str(pack),
            "--key",
            str(key),
            "--require-sig",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    assert "signature ok" in verify.stdout
    assert '"ok": true' in verify.stdout


def test_refuses_tampered_weight(tmp_path: Path) -> None:
    pack = _write_fake_pack(tmp_path)
    key = tmp_path / "root.hmac"
    key.write_text("k\n", encoding="utf-8")
    subprocess.run(
        [sys.executable, str(VERIFY), "--pack-dir", str(pack), "--key", str(key), "--sign"],
        check=True,
        capture_output=True,
        text=True,
    )
    # Tamper after sign — verify must fail
    (pack / "weights" / "qwen2.5-coder-14b-q5_k_m.gguf").write_bytes(b"tampered-weight")
    bad = subprocess.run(
        [
            sys.executable,
            str(VERIFY),
            "--pack-dir",
            str(pack),
            "--key",
            str(key),
            "--require-sig",
        ],
        capture_output=True,
        text=True,
    )
    assert bad.returncode == 1
    assert "mismatch" in bad.stderr.lower()


def test_refuses_missing_weight(tmp_path: Path) -> None:
    pack = _write_fake_pack(tmp_path, omit_weight=True)
    # Provide checksums only for the present embed file — code model still missing
    embed = pack / "weights" / "nomic-embed-text.gguf"
    (pack / "checksums.sha256").write_text(
        f"{_sha256(embed.read_bytes())}  weights/nomic-embed-text.gguf\n",
        encoding="utf-8",
    )
    bad = subprocess.run(
        [sys.executable, str(VERIFY), "--pack-dir", str(pack)],
        capture_output=True,
        text=True,
    )
    assert bad.returncode == 1
    assert "missing" in bad.stderr.lower()


def test_refuses_unsigned_when_required(tmp_path: Path) -> None:
    pack = _write_fake_pack(tmp_path)
    key = tmp_path / "root.hmac"
    key.write_text("k\n", encoding="utf-8")
    bad = subprocess.run(
        [
            sys.executable,
            str(VERIFY),
            "--pack-dir",
            str(pack),
            "--key",
            str(key),
            "--require-sig",
        ],
        capture_output=True,
        text=True,
    )
    assert bad.returncode == 1
    assert "unsigned" in bad.stderr.lower() or "pack.sig" in bad.stderr.lower()


def test_fetch_refuses_without_dev_tether() -> None:
    bad = subprocess.run(
        ["bash", str(FETCH)],
        capture_output=True,
        text=True,
        env={k: v for k, v in __import__("os").environ.items() if k != "AIRCODE_DEV_TETHER"},
    )
    assert bad.returncode == 2
    assert "founder/dev_tether" in bad.stderr.lower() or "refusing" in bad.stderr.lower()


def test_fetch_refuses_airgap_mode() -> None:
    import os

    env = {**os.environ, "AIRCODE_DEV_TETHER": "1", "AIRCODE_NETWORK_MODE": "airgap"}
    bad = subprocess.run(["bash", str(FETCH)], capture_output=True, text=True, env=env)
    assert bad.returncode == 2
    assert "airgap" in bad.stderr.lower()
