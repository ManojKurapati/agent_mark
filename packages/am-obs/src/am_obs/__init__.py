"""Observability primitives for agent-mark."""

from am_obs.logging import bind_context, configure_logging, get_logger
from am_obs.tracing import (
    configure_tracing,
    current_trace_id,
    traced_agent,
    tracer,
)

__all__ = [
    "bind_context",
    "configure_logging",
    "configure_tracing",
    "current_trace_id",
    "get_logger",
    "traced_agent",
    "tracer",
]

__version__ = "0.0.1"
