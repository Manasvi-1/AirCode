"""Repo indexer unit tests (CPU only)."""

from __future__ import annotations

from pathlib import Path

from aircode_gateway.indexer import index_stats, read_documents


def test_read_documents_skips_venv_and_weights(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("print('hi')\n", encoding="utf-8")
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv" / "x.py").write_text("secret\n", encoding="utf-8")
    (tmp_path / "model.gguf").write_bytes(b"\x00\x01")
    docs = read_documents(tmp_path)
    paths = {d["path"] for d in docs}
    assert "src/main.py" in paths
    assert not any(".venv" in p for p in paths)
    assert "model.gguf" not in paths
    assert index_stats(docs)["documents"] >= 1
