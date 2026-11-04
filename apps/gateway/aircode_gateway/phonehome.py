"""Never-phone-home guards: block vendor/founder egress from gateway code paths."""

from __future__ import annotations

from urllib.parse import urlparse

# Hosts that must never be contacted from customer builds
DEFAULT_DENYLIST = frozenset(
    {
        "api.openai.com",
        "api.anthropic.com",
        "telemetry.continue.dev",
        "control.cursor.sh",
        "api2.cursor.sh",
        "marketplace.visualstudio.com",
        "huggingface.co",
        "ollama.com",
        "registry.ollama.ai",
        "sentry.io",
        "posthog.com",
        "segment.io",
        "amplitude.com",
    }
)


class PhoneHomeBlocked(RuntimeError):
    """Raised when code attempts a forbidden outbound destination."""


def host_of(url: str) -> str:
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower().rstrip(".")
    return host


def assert_url_allowed(
    url: str,
    *,
    phone_home: int,
    network_mode: str,
    denylist: frozenset[str] | set[str] | tuple[str, ...] = DEFAULT_DENYLIST,
    allowed_hosts: frozenset[str] | set[str] | None = None,
) -> None:
    """
    Enforce never-phone-home.

    - phone_home must be 0 on customer paths.
    - Destinations on the denylist are always rejected when phone_home=0.
    - In airgap mode, only loopback / explicit allowed_hosts (e.g. local Ollama) are OK.
    """
    if phone_home != 0 and network_mode == "airgap":
        raise PhoneHomeBlocked("AIRCODE_PHONE_HOME must be 0 in airgap mode")

    host = host_of(url)
    if not host:
        raise PhoneHomeBlocked(f"invalid URL (no host): {url!r}")

    if phone_home == 0 and host in denylist:
        raise PhoneHomeBlocked(f"blocked destination (never phone home): {host}")

    if network_mode == "airgap":
        loopback = host in {"127.0.0.1", "localhost", "::1"}
        # Docker Compose service names / private LAN are customer-local
        privateish = host.startswith("10.") or host.startswith("192.168.") or host.startswith("172.")
        compose_local = host in {"ollama", "gateway", "aircode-gateway"}
        allow = allowed_hosts or frozenset()
        if not (loopback or privateish or compose_local or host in allow):
            # Still reject public denylist; for other public hosts refuse in airgap
            if "." in host and not privateish and host not in allow and not compose_local:
                # Allow short docker DNS names without dots already handled
                if host.count(".") >= 1 and not privateish:
                    raise PhoneHomeBlocked(
                        f"airgap mode refuses non-local destination: {host}"
                    )


def scan_text_for_phonehome(text: str, denylist: frozenset[str] = DEFAULT_DENYLIST) -> list[str]:
    """Return denylist hosts found as substrings in config/source text."""
    lower = text.lower()
    return sorted(h for h in denylist if h in lower)
