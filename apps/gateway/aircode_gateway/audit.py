"""Append-only JSONL audit log. Full prompts off by default."""

from __future__ import annotations

import json
import threading
import time
import uuid
from pathlib import Path
from typing import Any


class AuditLogger:
    def __init__(self, path: Path, full_prompts: bool = False) -> None:
        self.path = path
        self.full_prompts = full_prompts
        self._lock = threading.Lock()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.touch()

    def write(self, event: dict[str, Any]) -> str:
        record = {
            "id": str(uuid.uuid4()),
            "ts": time.time(),
            **event,
        }
        line = json.dumps(record, ensure_ascii=False, separators=(",", ":"))
        with self._lock:
            with self.path.open("a", encoding="utf-8") as f:
                f.write(line + "\n")
        return record["id"]

    def request(
        self,
        *,
        action: str,
        subject: str | None = None,
        model: str | None = None,
        status: int | None = None,
        meta: dict[str, Any] | None = None,
        prompt: str | None = None,
    ) -> str:
        payload: dict[str, Any] = {
            "action": action,
            "subject": subject,
            "model": model,
            "status": status,
            "meta": meta or {},
        }
        if self.full_prompts and prompt is not None:
            payload["prompt"] = prompt
        elif prompt is not None:
            payload["prompt_chars"] = len(prompt)
        return self.write(payload)

    def read_tail(self, n: int = 100) -> list[dict[str, Any]]:
        with self._lock:
            lines = self.path.read_text(encoding="utf-8").splitlines()
        out: list[dict[str, Any]] = []
        for line in lines[-n:]:
            if line.strip():
                out.append(json.loads(line))
        return out
