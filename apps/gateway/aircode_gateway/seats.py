"""Local seat registry (v1) — file-backed JSON, no cloud IdP."""

from __future__ import annotations

import json
import threading
import time
import uuid
from pathlib import Path
from typing import Any


class SeatStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self._lock = threading.Lock()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._write({"seats": []})

    def _read(self) -> dict[str, Any]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _write(self, data: dict[str, Any]) -> None:
        self.path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    def list_seats(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._read().get("seats", []))

    def add_seat(self, name: str, role: str = "developer") -> dict[str, Any]:
        seat = {
            "id": str(uuid.uuid4()),
            "name": name.strip(),
            "role": role,
            "created_ts": time.time(),
            "active": True,
        }
        with self._lock:
            data = self._read()
            data.setdefault("seats", []).append(seat)
            self._write(data)
        return seat

    def deactivate(self, seat_id: str) -> bool:
        with self._lock:
            data = self._read()
            found = False
            for s in data.get("seats", []):
                if s.get("id") == seat_id:
                    s["active"] = False
                    found = True
            if found:
                self._write(data)
            return found
