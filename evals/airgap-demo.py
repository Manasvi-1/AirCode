#!/usr/bin/env python3
"""Air-gap demo harness (GPU-free when gateway is up with hash-embed fallback).

Checks:
  1) /health phone_home == 0 and network_mode == airgap
  2) /admin/phone-home ok
  3) RAG index + search on sample policy text
  4) Desk config telemetry off (local file assertion)

Does not require Ollama or NIC unplug (those are manual demo steps).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DESK_CONFIG = REPO / "apps" / "desk" / "continue" / "config.json"


def api(base: str, path: str, token: str, method: str = "GET", body: dict | None = None):
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        base.rstrip("/") + path,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--gateway", default=os.environ.get("AIRCODE_GATEWAY", "http://127.0.0.1:8080"))
    p.add_argument("--token", default=os.environ.get("AIRCODE_API_TOKEN", "dev-token"))
    p.add_argument("--offline-only", action="store_true", help="Skip live gateway; check local artifacts only")
    args = p.parse_args()

    desk = json.loads(DESK_CONFIG.read_text(encoding="utf-8"))
    assert desk.get("ALLOW_ANONYMOUS_TELEMETRY") is False, "Desk telemetry must be off"
    print("OK desk telemetry disabled")

    phone_env = (REPO / "image" / "rootfs-overlay" / "etc" / "aircode" / "phone-home.env").read_text()
    assert "PHONE_HOME=0" in phone_env
    print("OK image PHONE_HOME=0")

    if args.offline_only:
        print("airgap-demo offline-only PASS")
        return 0

    try:
        health = api(args.gateway, "/health", args.token)
    except urllib.error.URLError as e:
        print(f"gateway not reachable ({e}); re-run with --offline-only or start gateway", file=sys.stderr)
        return 2

    assert health.get("phone_home") == 0, health
    assert health.get("network_mode") == "airgap", health
    print("OK health airgap")

    ph = api(args.gateway, "/admin/phone-home", args.token)
    assert ph.get("ok") is True
    print("OK phone-home")

    idx = api(
        args.gateway,
        "/v1/rag/index",
        args.token,
        method="POST",
        body={
            "documents": [
                {
                    "path": "policy.md",
                    "text": "Customer source is never used for training. Never phone home.",
                }
            ]
        },
    )
    assert idx.get("chunks", 0) >= 1
    hits = api(
        args.gateway,
        "/v1/rag/search",
        args.token,
        method="POST",
        body={"query": "training customer source", "top_k": 3},
    )
    assert hits.get("hits"), hits
    print("OK rag index/search")
    chat = api(
        args.gateway,
        "/v1/rag/chat",
        args.token,
        method="POST",
        body={"query": "Is customer source used for training?", "top_k": 3},
    )
    assert chat.get("choices") or chat.get("aircode_rag_hits") is not None
    print("OK rag chat")
    print("airgap-demo PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
