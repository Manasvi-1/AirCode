"""Gateway settings. Customer builds must keep PHONE_HOME=0."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AIRCODE_", env_file=".env", extra="ignore")

    phone_home: int = Field(default=0, description="Must be 0 on customer images")
    api_token: str = Field(default="dev-token", description="Bearer token for Desk clients")
    ollama_base: str = Field(default="http://127.0.0.1:11434")
    audit_path: Path = Field(default=Path("/tmp/aircode-audit.jsonl"))
    audit_full_prompts: bool = Field(default=False)
    rag_path: Path = Field(default=Path("/tmp/aircode-lancedb"))
    seats_path: Path = Field(default=Path("/tmp/aircode-seats.json"))
    model_pack_manifest: Path = Field(
        default=Path(__file__).resolve().parents[3] / "models" / "packs" / "qwen25-coder-14b.manifest.json"
    )
    # Comma-separated absolute roots allowed for /v1/rag/index-path (empty = deny all paths)
    index_allow_roots: str = Field(default="")
    # Offline media (USB update / model packs). Empty → reuse index_allow_roots.
    media_allow_roots: str = Field(
        default="",
        description="Absolute roots for Admin update/model-pack verify paths",
    )
    bind_host: str = Field(default="127.0.0.1")
    port: int = Field(default=8080)
    network_mode: str = Field(default="airgap")  # airgap | allowlisted_sync | dev_tether
    request_timeout_s: float = Field(default=120.0)
    rate_limit_per_min: int = Field(default=120, description="Authenticated requests per token per minute")
    agent_writes_enabled: bool = Field(default=True)
    agent_max_write_bytes: int = Field(default=256_000)
    demo_mock: bool = Field(
        default=False,
        description="When true, serve mock LLM responses (GPU-free funder demo)",
    )
    max_body_bytes: int = Field(default=2_000_000)
    cors_origins: str = Field(
        default=(
            "http://127.0.0.1:8090,http://localhost:8090,"
            "http://127.0.0.1:8091,http://localhost:8091"
        ),
        description="Comma-separated Admin + Desk Web origins; empty disables CORS",
    )
    tls_cert: str = Field(default="", description="Optional PEM cert path for HTTPS")
    tls_key: str = Field(default="", description="Optional PEM key path for HTTPS")
    terminal_tools_enabled: bool = Field(
        default=False,
        description="Admin kill switch: Desk terminal tools allowed (default off for PoC)",
    )

    def allow_roots(self) -> list[Path]:
        if not self.index_allow_roots.strip():
            return []
        return [Path(p.strip()).resolve() for p in self.index_allow_roots.split(",") if p.strip()]

    def media_roots(self) -> list[Path]:
        raw = self.media_allow_roots.strip() or self.index_allow_roots.strip()
        if not raw:
            return []
        return [Path(p.strip()).resolve() for p in raw.split(",") if p.strip()]

    # Deny-list of vendor telemetry / founder / marketplace hosts (never connect)
    blocked_hosts: tuple[str, ...] = Field(
        default=(
            "api.openai.com",
            "api.anthropic.com",
            "telemetry.continue.dev",
            "control.cursor.sh",
            "api2.cursor.sh",
            "marketplace.visualstudio.com",
            "github.com",  # customer air-gap: no auto pulls
            "huggingface.co",
            "ollama.com",
            "registry.ollama.ai",
        )
    )

    @field_validator("phone_home")
    @classmethod
    def phone_home_must_be_off_unless_dev(cls, v: int) -> int:
        if v not in (0, 1):
            raise ValueError("AIRCODE_PHONE_HOME must be 0 or 1")
        return v

    @property
    def phone_home_disabled(self) -> bool:
        return self.phone_home == 0

    def assert_customer_safe(self) -> None:
        """Raise if configuration would allow founder/vendor phone-home on customer path."""
        if self.network_mode == "airgap" and self.phone_home != 0:
            raise RuntimeError(
                "Refusing to start: airgap mode requires AIRCODE_PHONE_HOME=0 "
                "(see docs/never-phone-home.md)"
            )


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    s.assert_customer_safe()
    return s
