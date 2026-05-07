# Architecture

The product spec lives in [/prd.md](../../prd.md). The implementation plan lives in
the planning doc (`/Users/klm/.claude/plans/go-through-this-and-stateful-rabbit.md`).

## Layers

```
                ┌─────────────────────────────┐
                │  L11  Frontend (Next.js)    │
                ├─────────────────────────────┤
                │  L10  FastAPI gateway       │   SSE / WebSocket
                ├─────────────────────────────┤
                │  L9   HITL & Governance     │   Temporal signals
                ├─────────────────────────────┤
                │  L8   Learning layer        │   Bandits, RL, prompt opt
                ├─────────────────────────────┤
                │  L7   Temporal workflows    │   Durable execution
                ├─────────────────────────────┤
                │  L6   Kafka (Redpanda)      │   Event stream
                ├─────────────────────────────┤
                │  L5   Agent runtime         │   Claude Agent SDK
                │       CMO + 9 specialists   │
                ├─────────────────────────────┤
                │  L4   MCP tooling           │   Research, publishing,
                │                             │   design, analytics, …
                ├─────────────────────────────┤
                │  L3   Memory                │   Redis / Postgres /
                │                             │   Pinecone or Qdrant
                ├─────────────────────────────┤
                │  L2   Observability         │   structlog + OTel + Langfuse
                ├─────────────────────────────┤
                │  L1   Config & Secrets      │   pydantic-settings
                ├─────────────────────────────┤
                │  L0   Foundation            │   uv + ruff + pyright + CI
                └─────────────────────────────┘
```

## Boundary rule (load-bearing)

**Kafka = facts about the world.** Append-only events for analytics & learning.
**Temporal = how we get there.** Durable agent execution with retries and HITL signals.

They never overlap. See [ADR-0002](../adr/ADR-0002-event-schema.md).

## Where things live

| Concern | Package | Notes |
|---|---|---|
| Domain models, IDs, errors, events | [am-core](../../packages/am-core/) | No internal deps |
| LLM access, model routing, prompt cache | [am-llm](../../packages/am-llm/) | Single chokepoint to Anthropic |
| Tracing, logging, `@traced_agent` | [am-obs](../../packages/am-obs/) | Required at every agent entrypoint |
| Memory abstractions (planned) | `am-memory` | Short / long / semantic |
| MCP tool servers (planned) | `am-mcp-tools` | One server per capability |
| Governance hook + agent (planned) | `am-governance` | Pre-tool-use + verdict |
| Learning (planned) | `am-learning` | Bandits, RL, prompt optimizer |

## Diagrams

C4 diagrams in Structurizr DSL will land in [c4/](c4/) at end of M2.
