# ADR-0001: Engineering standards & stack

- **Status:** Accepted
- **Date:** 2026-05-07

## Context

agent-mark is a greenfield, production-grade multi-agent system that will run autonomously, write to external platforms (LinkedIn, Buffer, …), and spend money via Anthropic API calls. Failures are visible to customers and to our cost ceiling. We need a quality bar that fails loudly and early, not silently in production.

## Decision

### Language & runtime
- Python **3.12.7** (pinned via `.python-version`).
- `uv` workspaces (single source of truth in [pyproject.toml](../../pyproject.toml)). Pin direct deps exactly; lock file is committed.

### Type safety
- **Pyright `strict`** repo-wide from day one. No `mypy` (slower, weaker on generics, strict mode less complete).
- **Pydantic v2** for every I/O model with project-wide defaults: `extra="forbid"`, `frozen=True`, `strict=True`, `validate_assignment=True`. Defined once in [`am_core.base.StrictModel`](../../packages/am-core/src/am_core/base.py).
- `dict[str, Any]` is forbidden outside the LLM-boundary parser ([`am_llm.client.ModelClient.parse`](../../packages/am-llm/src/am_llm/client.py)). Enforced by code review and a planned ruff custom rule.
- No bare `# type: ignore`. All ignores must carry a code and a justification comment; CI greps for bare ones and fails.

### Lint & format
- **Ruff only** (lint + format) — replaces black, isort, flake8, pyupgrade, pylint. Rule sets enabled: `E F W I B C4 UP S RUF ASYNC SIM TID PTH PL PERF FBT RET ARG ANN T20 DTZ LOG G ICN PIE TRY FURB ERA`. Line length 100.
- **Pre-commit** runs ruff + pyright + gitleaks + uv-lock-check + import-linter on staged files. Mirrored in CI.

### Tests
- **pytest** + `pytest-asyncio` (mode=auto). Branch coverage on. Coverage gates: ≥90% on `am-*`, ≥85% on `agents/*`, ≥70% on `services/*`.
- **Hypothesis** for parsers/validators.
- **syrupy** for prompt-template snapshot tests (CODEOWNED).
- **testcontainers-python** for integration tests (Postgres, Redpanda, Temporal dev server).
- LLM determinism via cassette replay (custom transport hashing `(model, messages, tools, temperature)`). CI runs replay-only; `make record-cassettes` re-records locally with a real key.
- A small live-eval suite gated on `eval:live` label or nightly cron, cost-capped at $5/run.

### Security
- Ruff `S` rules (= bandit), `pip-audit` strict, `gitleaks` (custom rules for Anthropic/AWS/Pinecone/Buffer/Figma keys), Renovate for grouped dependency updates, CycloneDX SBOM per service, Trivy on images.
- All externally-sourced text is wrapped in `<untrusted>...</untrusted>` in prompts; system prompts contain explicit guards; the Governance Agent runs a second-pass injection classifier (Haiku) before any tool-using agent acts on scraped content.

### Observability
- **structlog** JSON in prod, console in dev. Mandatory keys: `trace_id, span_id, agent, campaign_id, tenant_id, brand_id`.
- **OpenTelemetry** auto-instrumentation; manual spans required at every agent boundary. Every agent entrypoint is wrapped in [`@traced_agent`](../../packages/am-obs/src/am_obs/tracing.py) — enforced by import-linter contract (planned).
- **Langfuse** spans on every Claude call; cost computed from a versioned price table in [`am_llm.pricing`](../../packages/am-llm/src/am_llm/pricing.py).

### Cost discipline
- Prompt caching is **mandatory** — [`am_llm.cache.require_cache_control`](../../packages/am-llm/src/am_llm/cache.py) refuses uncached system prompts >1024 chars.
- Per-agent token budgets in `agents/<name>/budget.yaml`. Langfuse alerts at 80%, page at 100%.
- Haiku 4.5 is the default. Opus 4.7 only with an entry in `am_llm.models.OPUS_ALLOWLIST`. See [ADR-0003](ADR-0003-model-routing.md).

### CI/CD
- GitHub Actions, parallel jobs, all required for merge: `lint, typecheck, arch, unit, integration, contract, security, eval-replay, build`.
- Branch protection: linear history, signed commits, no force-push, mandatory CODEOWNERS approval.
- Trunk-based with feature flags; Conventional Commits enforced.

## Consequences

- Strict gates from day one means productivity feels slower for the first sprint and faster forever after.
- Pinning exact dep versions plus lock file makes builds reproducible at the cost of more frequent Renovate noise.
- Forbidding `dict[str, Any]` outside the LLM boundary forces every model output to be a Pydantic class, which raises the design pressure on prompt engineers — by design, since unparseable outputs are bugs we want to catch immediately.

## Alternatives considered

- **mypy instead of pyright:** rejected. Slower, weaker generics, weaker strict mode.
- **Black + isort + flake8 + bandit:** rejected. Ruff is one tool, faster, single config.
- **Poetry instead of uv:** rejected. Slower resolver, weaker workspace story; uv is becoming the de facto standard.
- **OpenAPI / proto for events:** considered. Avro via Schema Registry chosen for compactness and registry tooling; revisit when we have non-Python consumers.
