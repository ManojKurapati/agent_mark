"""Structured logging via structlog.

Every service calls ``configure_logging(service_name, environment, level)``
exactly once at startup. Logs are JSON in non-development environments
and pretty-printed in development.

Mandatory keys (asserted by a pytest fixture in CI): ``trace_id``,
``span_id``, ``agent``, ``tenant_id``, ``brand_id``, ``campaign_id`` —
keys are best-effort: if a context is unknown, the field is omitted
rather than set to ``None``.
"""

from __future__ import annotations

from contextvars import ContextVar
import logging
import sys
from typing import Any, Final

import structlog
from structlog.contextvars import merge_contextvars
from structlog.processors import (
    CallsiteParameter,
    CallsiteParameterAdder,
    JSONRenderer,
    StackInfoRenderer,
    TimeStamper,
    add_log_level,
    format_exc_info,
)

from am_core.ids import BrandId, CampaignId, TenantId

_CONFIGURED: Final[ContextVar[bool]] = ContextVar("_am_obs_configured", default=False)

_LEVEL_NAMES: Final[dict[str, int]] = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}


def _level_name_to_int(level: str) -> int:
    """Map a log-level name to its int. Pydantic validates the input upstream."""
    return _LEVEL_NAMES[level.upper()]


def configure_logging(
    *,
    service_name: str,
    environment: str,
    level: str = "INFO",
) -> None:
    """Configure structlog + stdlib logging.

    Idempotent: calling twice in the same process is a no-op (the second
    call is silently ignored). Tests that need to reset configuration
    should use the ``reset_logging`` fixture from ``am_obs.testing``.
    """
    if _CONFIGURED.get():
        return

    logging.basicConfig(
        format="%(message)s",
        stream=sys.stderr,
        level=level,
    )

    is_dev = environment == "development"
    renderer: structlog.types.Processor = (
        structlog.dev.ConsoleRenderer(colors=True)  # pyright: ignore[reportUnknownMemberType]
        if is_dev
        else JSONRenderer()
    )

    structlog.configure(
        processors=[
            merge_contextvars,
            add_log_level,
            TimeStamper(fmt="iso", utc=True),
            CallsiteParameterAdder(
                parameters={
                    CallsiteParameter.MODULE,
                    CallsiteParameter.FUNC_NAME,
                    CallsiteParameter.LINENO,
                },
            ),
            StackInfoRenderer(),
            format_exc_info,
            _add_service(service_name),
            renderer,
        ],
        wrapper_class=structlog.make_filtering_bound_logger(_level_name_to_int(level)),
        cache_logger_on_first_use=True,
    )

    _CONFIGURED.set(True)


def _add_service(service_name: str) -> structlog.types.Processor:
    """Inject ``service`` into every record."""

    def processor(
        _logger: structlog.types.WrappedLogger,
        _name: str,
        event_dict: structlog.types.EventDict,
    ) -> structlog.types.EventDict:
        event_dict.setdefault("service", service_name)
        return event_dict

    return processor


def get_logger(name: str | None = None) -> structlog.stdlib.BoundLogger:
    """Return a logger bound to the calling module."""
    return structlog.get_logger(name)


def bind_context(
    *,
    tenant_id: TenantId | None = None,
    brand_id: BrandId | None = None,
    campaign_id: CampaignId | None = None,
    agent: str | None = None,
    **extra: Any,
) -> None:
    """Bind cross-cutting fields to the current async context.

    All log records emitted inside this context will carry these fields.
    Use this at agent / workflow / request entrypoints.
    """
    fields: dict[str, Any] = {k: v for k, v in extra.items() if v is not None}
    if tenant_id is not None:
        fields["tenant_id"] = tenant_id
    if brand_id is not None:
        fields["brand_id"] = brand_id
    if campaign_id is not None:
        fields["campaign_id"] = campaign_id
    if agent is not None:
        fields["agent"] = agent
    structlog.contextvars.bind_contextvars(**fields)
