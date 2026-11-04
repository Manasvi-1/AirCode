"""Bake / harden / overlay completeness (no root, no GPU)."""

from __future__ import annotations

import subprocess
import tarfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def test_bake_rootfs_tarball(tmp_path: Path) -> None:
    out = tmp_path / "overlay.tgz"
    subprocess.run(
        ["bash", str(REPO / "scripts" / "bake-rootfs.sh"), str(out)],
        check=True,
        capture_output=True,
        text=True,
    )
    assert out.is_file()
    with tarfile.open(out, "r:gz") as tf:
        names = tf.getnames()
    assert any("phone-home.env" in n for n in names)
    assert any("aircode-gateway.service" in n for n in names)
    assert any("disable-phone-home.list" in n for n in names)
    assert any(n.endswith("VERSION") for n in names)


def test_harden_host_dry_run() -> None:
    out = subprocess.run(
        ["bash", str(REPO / "scripts" / "harden-host.sh")],
        check=True,
        capture_output=True,
        text=True,
        env={**dict(**{k: v for k, v in __import__("os").environ.items()}), "DRY_RUN": "1"},
    )
    assert "PHONE_HOME=0" in out.stdout or "harden-host" in out.stdout
    assert "DRY:" in out.stdout


def test_overlay_lists_cloud_init() -> None:
    text = (REPO / "image/rootfs-overlay/etc/aircode/disable-phone-home.list").read_text()
    assert "cloud-init.service" in text
    assert "apt-daily.timer" in text


def test_sbom_generate(tmp_path: Path) -> None:
    out = tmp_path / "sbom.json"
    subprocess.run(
        [
            "python3",
            str(REPO / "packages" / "sbom" / "generate.py"),
            "-o",
            str(out),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    data = __import__("json").loads(out.read_text())
    assert data["spdxVersion"].startswith("SPDX-")
    assert len(data["packages"]) >= 3
