# agent-mark

Multi-agentic marketing system. See [prd.md](prd.md) for the product spec and
[/Users/klm/.claude/plans/go-through-this-and-stateful-rabbit.md](../.claude/plans/go-through-this-and-stateful-rabbit.md)
for the implementation plan (also linked from [docs/architecture/](docs/architecture/)).

## Stack

- Python 3.12 / `uv` workspaces
- [Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk-python) — orchestrator + subagents + MCP tools
- Claude Opus 4.7 + Haiku 4.5 (no other LLM providers)
- Postgres 16, Redpanda (Kafka API), Temporal, Pinecone (Qdrant local), MinIO/S3
- FastAPI, Next.js 15 dashboard
- Langfuse (LLM tracing) + OpenTelemetry + Grafana

## Quickstart

```bash
make install      # uv sync + pre-commit install
make dev          # boot local infra (Postgres, Redpanda, Temporal, Qdrant, MinIO, Langfuse, Grafana)
make migrate      # alembic upgrade head
make seed         # seed demo brand
make ci           # lock-check + lint + typecheck + arch + tests
```

## Layout

```
packages/      # am-core, am-llm, am-memory, am-mcp-tools, am-eval, am-obs, am-governance, am-learning
agents/        # cmo, research, strategy, copy, design, video, governance, publishing, engagement, analytics, learning
services/      # api (FastAPI), worker (Temporal), consumer (Kafka)
infra/         # docker-compose, terraform, helm
migrations/    # Alembic
docs/          # ADRs, architecture, runbooks, slos.yaml
tests/         # unit, integration, contract, eval
```

## Engineering standards

CI-enforced; see [docs/adr/ADR-0001-engineering-standards.md](docs/adr/ADR-0001-engineering-standards.md).

- Pyright **strict** repo-wide
- Ruff (lint + format) — single source of truth
- Pydantic v2 with `extra="forbid", frozen=True, strict=True` defaults
- Coverage gates: ≥90% on `am-*`, ≥85% on `agents/*`, ≥70% on `services/*`
- Prompt caching mandatory; `am-llm` refuses uncached system prompts >1024 tokens
- Haiku 4.5 default; Opus 4.7 only with an ADR-justified `model_policy.yaml` entry
- Every agent entrypoint wrapped in `@traced_agent` (enforced by import-linter)

See [docs/](docs/) for ADRs, architecture, and SLOs.
