# am-obs

Observability primitives — structured logging, OpenTelemetry tracing, and Langfuse LLM tracing.

Public surface:

- [`logging`](src/am_obs/logging.py) — `configure_logging()` and `get_logger()`.
- [`tracing`](src/am_obs/tracing.py) — `configure_tracing()`, `tracer()`, and the `@traced_agent` decorator (the only legal way to define an agent entrypoint).
- [`langfuse_provider`](src/am_obs/langfuse_provider.py) — `LangfuseProvider` for LLM call tracing (used by `am-llm`).

Mandatory log keys: `trace_id, span_id, agent, campaign_id, tenant_id, brand_id`. A pytest fixture asserts every emitted log carries `agent`.
