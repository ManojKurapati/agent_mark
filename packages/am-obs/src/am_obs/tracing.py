"""OpenTelemetry tracing + the ``@traced_agent`` decorator.

``@traced_agent`` is the only sanctioned way to define an agent
entrypoint. An import-linter contract (planned) bans direct
``ClaudeSDKClient.query`` calls outside ``@traced_agent``-decorated
functions. The decorator:

1. Opens an OTel span named ``agent.<role>``.
2. Binds ``agent=<role>`` to the structlog context.
3. Records duration, success/failure, and any ``GovernanceRejection``.
4. Re-raises errors so callers see them.

Async-only by design — every agent in agent-mark is async.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from contextlib import contextmanager
import functools
import time
from typing import Any, Final, ParamSpec, TypeVar

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.trace import Status, StatusCode, Tracer
import structlog

from am_core.errors import AgentMarkError, GovernanceRejection
from am_obs.logging import bind_context, get_logger

P = ParamSpec("P")
R = TypeVar("R")

_TRACER_NAME: Final[str] = "agentmark"
_log = get_logger(__name__)


def configure_tracing(
    *,
    service_name: str,
    environment: str,
    otel_endpoint: str | None,
) -> None:
    """Wire OpenTelemetry. Idempotent; first call wins.

    If ``otel_endpoint`` is None, spans are created and ended (so code
    paths exercise the same machinery) but never exported. This keeps
    tests fast and offline.
    """
    resource = Resource.create(
        {
            "service.name": service_name,
            "service.namespace": "agentmark",
            "deployment.environment": environment,
        }
    )
    provider = TracerProvider(resource=resource)

    if otel_endpoint is not None:
        # Imported lazily so unit tests don't require otlp deps at import time.
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
            OTLPSpanExporter,
        )

        provider.add_span_processor(
            BatchSpanProcessor(OTLPSpanExporter(endpoint=f"{otel_endpoint}/v1/traces"))
        )

    trace.set_tracer_provider(provider)


def tracer() -> Tracer:
    """Return the project tracer."""
    return trace.get_tracer(_TRACER_NAME)


def current_trace_id() -> str | None:
    """Return the current span's trace_id as a hex string, or None."""
    span = trace.get_current_span()
    ctx = span.get_span_context()
    if not ctx.is_valid:
        return None
    return format(ctx.trace_id, "032x")


def traced_agent(role: str) -> Callable[[Callable[P, Awaitable[R]]], Callable[P, Awaitable[R]]]:
    """Decorator: wrap an async agent entrypoint with tracing + logging.

    Usage::

        @traced_agent("copy")
        async def run_copy_agent(req: CopyRequest) -> CopyResult: ...
    """

    def decorator(fn: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
        @functools.wraps(fn)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            bind_context(agent=role)
            t0 = time.perf_counter()
            with tracer().start_as_current_span(f"agent.{role}") as span:
                span.set_attribute("agent.role", role)
                try:
                    result = await fn(*args, **kwargs)
                except GovernanceRejection as exc:
                    span.set_status(Status(StatusCode.ERROR, "governance_rejection"))
                    span.record_exception(exc)
                    _log.warning(
                        "agent.governance_rejection",
                        agent=role,
                        reason=str(exc),
                        duration_ms=int((time.perf_counter() - t0) * 1000),
                    )
                    raise
                except AgentMarkError as exc:
                    span.set_status(Status(StatusCode.ERROR, type(exc).__name__))
                    span.record_exception(exc)
                    _log.error(
                        "agent.error",
                        agent=role,
                        error_type=type(exc).__name__,
                        duration_ms=int((time.perf_counter() - t0) * 1000),
                        exc_info=True,
                    )
                    raise
                else:
                    span.set_status(Status(StatusCode.OK))
                    _log.info(
                        "agent.completed",
                        agent=role,
                        duration_ms=int((time.perf_counter() - t0) * 1000),
                    )
                    return result

        return wrapper

    return decorator


@contextmanager
def span(name: str, **attrs: Any) -> Any:
    """Convenience context manager for ad-hoc spans inside agent code."""
    with tracer().start_as_current_span(name) as s:
        for k, v in attrs.items():
            s.set_attribute(k, v)
        yield s


# Quiet pyright about unused contextlib import in some lint paths.
_ = structlog
