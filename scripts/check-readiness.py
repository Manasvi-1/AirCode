#!/usr/bin/env python3
"""AirCode v2 software readiness gate — fails if required PoC/funder artifacts missing."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = [
    "VERSION",
    "CHANGELOG.md",
    "SECURITY.md",
    "README.md",
    "docs/DEMO.md",
    "docs/INSTALL.md",
    "docs/DECISIONS-v2.md",
    "docs/INDEX.md",
    "docs/status/LIVE-STATUS.md",
    "docs/never-phone-home.md",
    "docs/threat-model.md",
    "docs/poc-one-pager.md",
    "docs/go-to-market/pitch-one-pager.md",
    "docs/go-to-market/loi-outline.md",
    "docs/go-to-market/discovery-call-script.md",
    "docs/go-to-market/demo-video-script.md",
    "docs/go-to-market/funder-readiness-checklist.md",
    "docs/go-to-market/icp-30-orgs.csv",
    "docs/security/customer-questionnaire-v2.md",
    "docs/security/data-handling.md",
    "docs/security/incident-response.md",
    "docs/security/air-gap-proof-notes.md",
    "docs/operations/poc-runbook.md",
    "docs/operations/support-boundaries.md",
    "docs/operations/model-packs.md",
    "apps/gateway/aircode_gateway/main.py",
    "apps/desk/continue/config.json",
    "apps/desk-web/index.html",
    "apps/admin/static/index.html",
    "scripts/demo.sh",
    "scripts/poc-stack.sh",
    "scripts/ollama-smoke.sh",
    "scripts/install-dev.sh",
    "scripts/run-gateway.sh",
    "scripts/verify-update.py",
    "scripts/verify-model-pack.py",
    "scripts/fetch-model-pack.sh",
    "scripts/egress-deny.sh",
    "scripts/bake-rootfs.sh",
    "scripts/make-release.sh",
    "models/packs/qwen25-coder-14b.manifest.json",
    "models/packs/README.md",
    "fixtures/sample-repo/auth.py",
    "image/rootfs-overlay/etc/aircode/phone-home.env",
]


def main() -> int:
    missing = [p for p in REQUIRED if not (ROOT / p).is_file()]
    desk = json.loads((ROOT / "apps/desk/continue/config.json").read_text(encoding="utf-8"))
    phone = (ROOT / "image/rootfs-overlay/etc/aircode/phone-home.env").read_text(encoding="utf-8")
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    errors = []
    if missing:
        errors.append("missing files: " + ", ".join(missing))
    if desk.get("ALLOW_ANONYMOUS_TELEMETRY") is not False:
        errors.append("Desk telemetry must be false")
    if "PHONE_HOME=0" not in phone:
        errors.append("overlay PHONE_HOME=0 missing")
    if not version.startswith("2."):
        errors.append(f"VERSION should be 2.x for this gate (got {version})")
    fetch = (ROOT / "scripts" / "fetch-model-pack.sh").read_text(encoding="utf-8")
    if "AIRCODE_DEV_TETHER" not in fetch:
        errors.append("fetch-model-pack.sh must require AIRCODE_DEV_TETHER")
    if "FOUNDER" not in fetch.upper() and "dev_tether" not in fetch:
        errors.append("fetch-model-pack.sh must be labeled founder/dev_tether only")
    report = {"version": version, "ok": not errors, "checked": len(REQUIRED), "errors": errors}
    print(json.dumps(report, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
