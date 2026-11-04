#!/usr/bin/env python3
"""Generate a minimal SPDX-lite SBOM for the gateway lockfile (no network)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def parse_requirements(path: Path) -> list[dict]:
    pkgs = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("-r"):
            continue
        m = re.match(r"([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+-]+)", line)
        if m:
            pkgs.append({"name": m.group(1), "versionInfo": m.group(2)})
    return pkgs


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument(
        "--requirements",
        type=Path,
        default=ROOT / "apps" / "gateway" / "requirements.txt",
    )
    p.add_argument("-o", "--output", type=Path, default=Path("/tmp/aircode-sbom.spdx.json"))
    args = p.parse_args()
    packages = parse_requirements(args.requirements)
    doc = {
        "spdxVersion": "SPDX-2.3",
        "dataLicense": "CC0-1.0",
        "SPDXID": "SPDXRef-DOCUMENT",
        "name": "aircode-gateway",
        "documentNamespace": f"https://aircode.local/spdx/{int(time.time())}",
        "creationInfo": {
            "created": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "creators": ["Tool: aircode-sbom-generate.py"],
        },
        "packages": [
            {
                "SPDXID": f"SPDXRef-Package-{i}",
                "name": pkg["name"],
                "versionInfo": pkg["versionInfo"],
                "downloadLocation": "NOASSERTION",
                "filesAnalyzed": False,
            }
            for i, pkg in enumerate(packages, start=1)
        ],
        "aircode": {
            "note": "Offline SBOM from pinned requirements; prefer Syft in CI when available",
            "requirements_sha256": hashlib.sha256(args.requirements.read_bytes()).hexdigest(),
        },
    }
    args.output.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
