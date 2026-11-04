"""Release tarball smoke (no network)."""

from __future__ import annotations

import subprocess
import tarfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def test_make_release_tarball(tmp_path: Path) -> None:
    out = tmp_path / "rel.tar.gz"
    subprocess.run(
        ["bash", str(REPO / "scripts" / "make-release.sh"), str(out)],
        check=True,
        capture_output=True,
        text=True,
    )
    assert out.is_file() and out.stat().st_size > 1000
    with tarfile.open(out, "r:gz") as tf:
        names = tf.getnames()
    assert any(n.endswith("READINESS.json") for n in names)
    assert any("docs/go-to-market/pitch-one-pager.md" in n for n in names)
    assert not any(".git/" in n for n in names)
