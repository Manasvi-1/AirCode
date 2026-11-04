"""Static checks on egress / air-gap scripts (no root, no GPU)."""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
EGRESS = REPO / "scripts" / "egress-deny.sh"
UFW = REPO / "image" / "rootfs-overlay" / "etc" / "aircode" / "ufw-airgap.rules"


def test_egress_script_exists_and_mentions_aircode_table() -> None:
    text = EGRESS.read_text(encoding="utf-8")
    assert "nft" in text
    assert "inet aircode" in text
    assert "PHONE_HOME" in text
    assert "policy drop" in text


def test_egress_script_dry_run_safe() -> None:
    text = EGRESS.read_text(encoding="utf-8")
    assert "EGRESS_DENY_DRY_RUN" in text


def test_ufw_rules_deny_outgoing() -> None:
    text = UFW.read_text(encoding="utf-8")
    assert "deny outgoing" in text
    assert "8080" in text
