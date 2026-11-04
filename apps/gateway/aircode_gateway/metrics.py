"""In-process demo metrics for Admin / pitch dashboard."""

from __future__ import annotations

import threading
import time
from typing import Any


class Metrics:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.started_ts = time.time()
        self.requests = 0
        self.chat = 0
        self.rag_search = 0
        self.rag_index = 0
        self.agent_apply = 0
        self.errors_4xx = 0
        self.errors_5xx = 0
        self.mock_replies = 0

    def incr(self, name: str, n: int = 1) -> None:
        with self._lock:
            if name == "started_ts" or not hasattr(self, name):
                return
            setattr(self, name, getattr(self, name) + n)

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "uptime_s": int(time.time() - self.started_ts),
                "requests": self.requests,
                "chat": self.chat,
                "rag_search": self.rag_search,
                "rag_index": self.rag_index,
                "agent_apply": self.agent_apply,
                "errors_4xx": self.errors_4xx,
                "errors_5xx": self.errors_5xx,
                "mock_replies": self.mock_replies,
            }
