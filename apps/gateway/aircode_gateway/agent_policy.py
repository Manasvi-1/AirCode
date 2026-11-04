"""Confirm-before-write agent policy — bounded file applies only."""

from __future__ import annotations

from pathlib import Path


class AgentPolicyError(ValueError):
    pass


def resolve_write_target(
    path: str,
    *,
    allow_roots: list[Path],
    max_bytes: int = 256_000,
    content: str = "",
) -> Path:
    if not allow_roots:
        raise AgentPolicyError("agent writes disabled (no AIRCODE_INDEX_ALLOW_ROOTS)")
    if len(content.encode("utf-8")) > max_bytes:
        raise AgentPolicyError(f"content exceeds max_bytes={max_bytes}")

    # Reject path tricks
    raw = Path(path)
    if raw.is_absolute():
        target = raw.resolve()
    else:
        # relative paths must be under the first allow root
        target = (allow_roots[0] / raw).resolve()

    for root in allow_roots:
        try:
            target.relative_to(root.resolve())
            break
        except ValueError:
            continue
    else:
        raise AgentPolicyError("path outside allowlisted roots")

    # Disallow escaping into sensitive names
    blocked_names = {".git", ".ssh", ".gnupg"}
    if any(part in blocked_names for part in target.parts):
        raise AgentPolicyError("refusing write into blocked path component")

    return target


def apply_write(*, path: Path, content: str, confirm: bool) -> None:
    if not confirm:
        raise AgentPolicyError("confirm=true required before write")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
