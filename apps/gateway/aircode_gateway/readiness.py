"""Static software readiness summary for Admin / funder demos."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from aircode_gateway import __version__


def software_readiness(repo_root: Path | None = None) -> dict[str, Any]:
    root = repo_root or Path(__file__).resolve().parents[3]
    checks = {
        "demo_script": (root / "scripts" / "demo.sh").is_file(),
        "never_phone_home_doc": (root / "docs" / "never-phone-home.md").is_file(),
        "questionnaire_v2": (root / "docs" / "security" / "customer-questionnaire-v2.md").is_file(),
        "pitch": (root / "docs" / "go-to-market" / "pitch-one-pager.md").is_file(),
        "loi_outline": (root / "docs" / "go-to-market" / "loi-outline.md").is_file(),
        "funder_checklist": (root / "docs" / "go-to-market" / "funder-readiness-checklist.md").is_file(),
        "sample_repo": (root / "fixtures" / "sample-repo" / "auth.py").is_file(),
        "phone_home_overlay": "PHONE_HOME=0"
        in (root / "image" / "rootfs-overlay" / "etc" / "aircode" / "phone-home.env").read_text(
            encoding="utf-8"
        ),
    }
    return {
        "version": __version__,
        "software_complete": all(checks.values()),
        "checks": checks,
        "leftovers": [
            "GPU metal + real model pack",
            "GitHub push when App sees AirCode",
            "Counsel-reviewed LOI / entity",
            "Physical ISO Packer bake",
        ],
    }
