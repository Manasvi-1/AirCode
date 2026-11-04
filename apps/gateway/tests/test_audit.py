"""Audit JSONL tests — metadata-only by default."""

from __future__ import annotations

import json
from pathlib import Path

from aircode_gateway.audit import AuditLogger


def test_audit_writes_jsonl(tmp_path: Path) -> None:
    path = tmp_path / "audit.jsonl"
    log = AuditLogger(path, full_prompts=False)
    eid = log.request(
        action="chat.completions",
        model="qwen2.5-coder:14b",
        status=200,
        prompt="secret source code here",
        meta={"messages": 1},
    )
    assert eid
    lines = path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    row = json.loads(lines[0])
    assert row["action"] == "chat.completions"
    assert row["prompt_chars"] == len("secret source code here")
    assert "prompt" not in row


def test_audit_full_prompts_opt_in(tmp_path: Path) -> None:
    path = tmp_path / "audit.jsonl"
    log = AuditLogger(path, full_prompts=True)
    log.request(action="chat.completions", prompt="hello", status=200)
    row = json.loads(path.read_text(encoding="utf-8").strip())
    assert row["prompt"] == "hello"


def test_audit_read_tail(tmp_path: Path) -> None:
    path = tmp_path / "audit.jsonl"
    log = AuditLogger(path)
    for i in range(5):
        log.write({"action": "ping", "meta": {"i": i}})
    tail = log.read_tail(2)
    assert len(tail) == 2
    assert tail[-1]["meta"]["i"] == 4
