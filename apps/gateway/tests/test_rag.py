"""LanceDB / hash-embed RAG tests — CPU only."""

from __future__ import annotations

from pathlib import Path

from aircode_gateway.rag import RagStore, chunk_text, hash_embed


def test_hash_embed_deterministic() -> None:
    a = hash_embed("def authenticate():")
    b = hash_embed("def authenticate():")
    assert a == b
    assert len(a) == 384


def test_hash_embed_normalized() -> None:
    import math

    v = hash_embed("AirCode never phones home")
    norm = math.sqrt(sum(x * x for x in v))
    assert abs(norm - 1.0) < 1e-5


def test_chunk_text() -> None:
    text = "a" * 2000
    chunks = chunk_text(text, max_chars=500, overlap=50)
    assert len(chunks) >= 4
    assert all(len(c) <= 500 for c in chunks)


def test_rag_index_and_search(tmp_path: Path) -> None:
    store = RagStore(tmp_path / "db")
    n = store.index_documents(
        [
            {
                "path": "auth.py",
                "text": "def authenticate(user, password):\n    return hash(password)\n",
            },
            {
                "path": "README.md",
                "text": "AirCode is an air-gapped coding appliance that never phones home.\n",
            },
        ]
    )
    assert n >= 2
    hits = store.search("authenticate password hash", top_k=3)
    assert hits
    assert any("auth" in (h.get("path") or "") for h in hits)
