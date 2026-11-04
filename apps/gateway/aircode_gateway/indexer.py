"""Local repo/folder indexer — never fetches remote remotes or vendor URLs."""

from __future__ import annotations

import fnmatch
from pathlib import Path
from typing import Iterator

DEFAULT_INCLUDE = (
    "*.py",
    "*.ts",
    "*.tsx",
    "*.js",
    "*.jsx",
    "*.go",
    "*.rs",
    "*.java",
    "*.kt",
    "*.md",
    "*.mdx",
    "*.txt",
    "*.json",
    "*.yaml",
    "*.yml",
    "*.toml",
    "*.sh",
    "*.sql",
    "*.css",
    "*.html",
    "Dockerfile",
    "Makefile",
)

DEFAULT_EXCLUDE_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "build",
    ".lancedb",
    "lancedb_data",
}

DEFAULT_EXCLUDE_GLOBS = (
    "*.gguf",
    "*.safetensors",
    "*.bin",
    "*.onnx",
    "*.pyc",
    "*.min.js",
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
)

MAX_FILE_BYTES = 512_000


def _matches_any(name: str, patterns: tuple[str, ...] | list[str]) -> bool:
    return any(fnmatch.fnmatch(name, p) or fnmatch.fnmatch(name.lower(), p.lower()) for p in patterns)


def iter_source_files(
    root: Path,
    *,
    include: tuple[str, ...] = DEFAULT_INCLUDE,
    exclude_dirs: set[str] | frozenset[str] = DEFAULT_EXCLUDE_DIRS,
    exclude_globs: tuple[str, ...] = DEFAULT_EXCLUDE_GLOBS,
    max_files: int = 5000,
) -> Iterator[Path]:
    root = root.resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"not a directory: {root}")
    count = 0
    for path in root.rglob("*"):
        if count >= max_files:
            break
        if not path.is_file():
            continue
        parts = set(path.relative_to(root).parts[:-1])
        if parts & set(exclude_dirs):
            continue
        name = path.name
        if _matches_any(name, exclude_globs):
            continue
        if name in include or _matches_any(name, include):
            count += 1
            yield path


def read_documents(
    root: Path,
    *,
    max_file_bytes: int = MAX_FILE_BYTES,
    max_files: int = 5000,
) -> list[dict[str, str]]:
    """Return [{path, text}] relative paths for RAG index."""
    root = root.resolve()
    docs: list[dict[str, str]] = []
    for path in iter_source_files(root, max_files=max_files):
        try:
            if path.stat().st_size > max_file_bytes:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if not text.strip():
            continue
        rel = str(path.relative_to(root)).replace("\\", "/")
        docs.append({"path": rel, "text": text})
    return docs


def index_stats(docs: list[dict[str, str]]) -> dict[str, int]:
    return {
        "documents": len(docs),
        "chars": sum(len(d["text"]) for d in docs),
    }
