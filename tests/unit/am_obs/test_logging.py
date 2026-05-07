"""Logging configuration."""

from __future__ import annotations

from am_core import BrandId, TenantId
from am_obs import bind_context, configure_logging, get_logger


def test_configure_logging_is_idempotent() -> None:
    configure_logging(service_name="test", environment="development", level="INFO")
    # Calling twice must not raise.
    configure_logging(service_name="test", environment="development", level="INFO")


def test_bind_context_does_not_raise() -> None:
    configure_logging(service_name="test", environment="development", level="INFO")
    bind_context(
        tenant_id=TenantId("t1"),
        brand_id=BrandId("b1"),
        agent="copy",
    )
    log = get_logger("test")
    # Smoke: emitting a log line in test should not raise.
    log.info("hello", extra_key="extra_value")
