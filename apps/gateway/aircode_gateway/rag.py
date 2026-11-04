"""LanceDB-backed RAG index. Uses hash embeddings when no embed model is available (GPU-free)."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any, Iterable

import numpy as np

EMBED_DIM = 384


def hash_embed(text: str, dim: int = EMBED_DIM) -> list[float]:
    """Deterministic CPU embedding for offline/dev/tests — not for production quality."""
    vec = np.zeros(dim, dtype=np.float32)
    tokens = re.findall(r"[a-zA-Z0-9_]+", text.lower())
    if not tokens:
        tokens = ["empty"]
    for tok in tokens:
        digest = hashlib.sha256(tok.encode("utf-8")).digest()
        for i in range(0, min(len(digest), 32)):
            idx = (digest[i] + i * 17) % dim
            vec[idx] += 1.0 + (digest[i] / 255.0)
    norm = float(np.linalg.norm(vec)) or 1.0
    vec /= norm
    return vec.tolist()


def chunk_text(text: str, *, max_chars: int = 800, overlap: int = 100) -> list[str]:
    text = text.strip()
    if not text:
        return []
    chunks: list[str] = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + max_chars, n)
        chunks.append(text[start:end])
        if end >= n:
            break
        start = max(0, end - overlap)
    return chunks


class RagStore:
    """Thin LanceDB wrapper. Falls back to in-memory list if lancedb unavailable."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.mkdir(parents=True, exist_ok=True)
        self._mem: list[dict[str, Any]] = []
        self._db = None
        self._table = None
        try:
            import lancedb

            self._db = lancedb.connect(str(self.path))
            names = set(self._db.table_names())
            if "chunks" in names:
                self._table = self._db.open_table("chunks")
            else:
                self._table = None
        except Exception:
            self._db = None
            self._table = None

    def index_documents(self, docs: Iterable[dict[str, str]]) -> int:
        """
        docs: iterable of {path, text}
        Returns number of chunks written.
        """
        rows: list[dict[str, Any]] = []
        for doc in docs:
            path = doc["path"]
            for i, chunk in enumerate(chunk_text(doc["text"])):
                rows.append(
                    {
                        "path": path,
                        "chunk_id": i,
                        "text": chunk,
                        "vector": hash_embed(chunk),
                    }
                )
        if not rows:
            return 0

        if self._db is not None:
            import pyarrow as pa

            schema = pa.schema(
                [
                    pa.field("path", pa.string()),
                    pa.field("chunk_id", pa.int32()),
                    pa.field("text", pa.string()),
                    pa.field("vector", pa.list_(pa.float32(), EMBED_DIM)),
                ]
            )
            table_data = pa.Table.from_pylist(rows, schema=schema)
            if self._table is None:
                self._table = self._db.create_table("chunks", table_data, mode="overwrite")
            else:
                self._table = self._db.create_table("chunks", table_data, mode="overwrite")
        else:
            self._mem = rows
        return len(rows)

    def search(self, query: str, *, top_k: int = 5) -> list[dict[str, Any]]:
        q = hash_embed(query)
        if self._table is not None:
            hits = self._table.search(q).limit(top_k).to_list()
            return [
                {
                    "path": h.get("path"),
                    "chunk_id": h.get("chunk_id"),
                    "text": h.get("text"),
                    "score": h.get("_distance"),
                }
                for h in hits
            ]
        # in-memory cosine
        qv = np.array(q, dtype=np.float32)
        scored: list[tuple[float, dict[str, Any]]] = []
        for row in self._mem:
            v = np.array(row["vector"], dtype=np.float32)
            score = float(np.dot(qv, v))
            scored.append((score, row))
        scored.sort(key=lambda x: x[0], reverse=True)
        out = []
        for score, row in scored[:top_k]:
            out.append(
                {
                    "path": row["path"],
                    "chunk_id": row["chunk_id"],
                    "text": row["text"],
                    "score": score,
                }
            )
        return out
