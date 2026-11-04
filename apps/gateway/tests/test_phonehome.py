"""Never-phone-home regression tests (no network / no GPU)."""

from __future__ import annotations

import pytest

from aircode_gateway.phonehome import (
    DEFAULT_DENYLIST,
    PhoneHomeBlocked,
    assert_url_allowed,
    scan_text_for_phonehome,
)


def test_denylist_blocks_openai() -> None:
    with pytest.raises(PhoneHomeBlocked):
        assert_url_allowed(
            "https://api.openai.com/v1/chat/completions",
            phone_home=0,
            network_mode="airgap",
        )


def test_denylist_blocks_continue_telemetry() -> None:
    with pytest.raises(PhoneHomeBlocked):
        assert_url_allowed(
            "https://telemetry.continue.dev/v1/event",
            phone_home=0,
            network_mode="airgap",
        )


def test_local_ollama_allowed() -> None:
    assert_url_allowed(
        "http://127.0.0.1:11434/v1/chat/completions",
        phone_home=0,
        network_mode="airgap",
    )


def test_compose_ollama_allowed() -> None:
    assert_url_allowed(
        "http://ollama:11434/api/tags",
        phone_home=0,
        network_mode="airgap",
    )


def test_airgap_rejects_public_host() -> None:
    with pytest.raises(PhoneHomeBlocked):
        assert_url_allowed(
            "https://example.com/anything",
            phone_home=0,
            network_mode="airgap",
        )


def test_phone_home_flag_incompatible_with_airgap() -> None:
    with pytest.raises(PhoneHomeBlocked):
        assert_url_allowed(
            "http://127.0.0.1:11434",
            phone_home=1,
            network_mode="airgap",
        )


def test_scan_config_for_telemetry_hosts() -> None:
    blob = 'apiBase: "http://127.0.0.1:8080"\n# do not use telemetry.continue.dev\n'
    found = scan_text_for_phonehome(blob)
    assert "telemetry.continue.dev" in found


def test_denylist_covers_core_vendors() -> None:
    for host in ("api.openai.com", "api.anthropic.com", "huggingface.co", "ollama.com"):
        assert host in DEFAULT_DENYLIST
