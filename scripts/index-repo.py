#!/usr/bin/env python3
"""Index a local repo/folder into AirCode Gateway RAG (LAN only).

Usage:
  AIRCODE_API_TOKEN=dev-token \\
  python3 scripts/index-repo.py --gateway http://127.0.0.1:8080 --path /data/repos/myapp

Does not clone remotes or call vendor APIs.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request


def main() -> int:
    p = argparse.ArgumentParser(description="Index local path via AirCode Gateway")
    p.add_argument("--gateway", default=os.environ.get("AIRCODE_GATEWAY", "http://127.0.0.1:8080"))
    p.add_argument("--path", required=True, help="Absolute path already allowlisted on gateway")
    p.add_argument("--token", default=os.environ.get("AIRCODE_API_TOKEN", "dev-token"))
    p.add_argument("--max-files", type=int, default=2000)
    args = p.parse_args()

    url = args.gateway.rstrip("/") + "/v1/rag/index-path"
    body = json.dumps({"path": args.path, "max_files": args.max_files}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Authorization": f"Bearer {args.token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print(e.read().decode("utf-8", errors="replace"), file=sys.stderr)
        return 1
    except urllib.error.URLError as e:
        print(f"gateway unreachable: {e}", file=sys.stderr)
        return 1

    print(json.dumps(data, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
