"""Settings base — the **only** sanctioned env reader.

Every service declares a ``Settings`` subclass of ``BaseAppSettings`` and
calls ``get_settings()`` once at startup. Do not call ``os.environ`` or
``os.getenv`` outside this module — a custom ruff rule (planned) and code
review will reject it.
"""

from __future__ import annotations

from functools import lru_cache
from typing import TypeVar

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

SettingsT = TypeVar("SettingsT", bound="BaseAppSettings")


class BaseAppSettings(BaseSettings):
    """Common settings every service inherits.

    Layered resolution (later wins): defaults → ``.env`` → process env →
    secret-manager provider (wired at deploy time, not in code).
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="forbid",
        case_sensitive=False,
        frozen=True,
    )

    environment: str = Field(
        default="development",
        pattern=r"^(development|staging|production|test)$",
    )
    service_name: str = Field(min_length=1, max_length=64)
    log_level: str = Field(
        default="INFO",
        pattern=r"^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$",
    )

    # OTel
    otel_endpoint: str | None = Field(
        default=None, description="OTLP HTTP endpoint, e.g. http://localhost:4318"
    )
    otel_service_namespace: str = Field(default="agentmark")

    # Langfuse — required in non-test environments; settings subclasses can
    # tighten this with a model_validator.
    langfuse_host: str | None = None
    langfuse_public_key: str | None = None
    langfuse_secret_key: str | None = None


@lru_cache(maxsize=32)
def get_settings(cls: type[SettingsT]) -> SettingsT:
    """Cached settings constructor.

    Each service calls ``get_settings(MyServiceSettings)`` exactly once at
    startup; subsequent calls (e.g. in request handlers) return the same
    instance. ``lru_cache`` on the class identity prevents accidental
    per-request re-parsing of the environment.

    The ``cls()`` call below has no positional args because pydantic-settings
    populates required fields from environment variables. pyright cannot see
    that, so we suppress the false positive.
    """
    return cls()  # pyright: ignore[reportCallIssue]
