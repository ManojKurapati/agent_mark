# ADR-0003: Model routing & Opus allow-list

- **Status:** Accepted
- **Date:** 2026-05-07

## Context

Claude Opus 4.7 is ~15× more expensive than Haiku 4.5 per output token. Without discipline, a multi-agent system can default to Opus everywhere "to be safe" and burn an order of magnitude more on Anthropic than necessary. We want explicit, reviewed decisions about where Opus's reasoning premium pays off.

## Decision

### Default

Haiku 4.5 (`claude-haiku-4-5-20251001`) is the default model for all agent calls.

### Opus allow-list

Opus 4.7 (`claude-opus-4-7`) is callable only from modules listed in [`am_llm.models.OPUS_ALLOWLIST`](../../packages/am-llm/src/am_llm/models.py). The check is enforced at runtime by `assert_opus_allowed(__name__)` inside `ModelClient.complete`.

Initial allow-list:

| Module | Why Opus | Eval that justifies it |
|---|---|---|
| `agents.cmo.agent` | Multi-agent planning needs deep reasoning to avoid runaway delegation loops | Opus reduces redundant subagent calls by ≥40% vs Haiku in the planning eval |
| `agents.strategy.agent` | Campaign strategy synthesis from research → calendar | Opus produces better-grounded calendars (RAG-anchored) on the strategy eval |
| `agents.governance.agent` | High-stakes brand/legal review; false negatives are PR risk | Opus catches ≥95% of seeded violations; Haiku ≤80% |
| `agents.learning.agent` | Pattern extraction from heterogeneous KPI data | Opus produces more coherent pattern hypotheses on the learning eval |
| `agents.copy.hooks` | Hook generation only — variants and rewrites use Haiku | Opus hooks have ~2× CTR uplift vs Haiku hooks on the cassette suite |

### Enforcement

1. **Runtime:** `ModelClient.complete` calls `assert_opus_allowed(caller_module)` for every Opus request. Module name is the caller's `__name__`, not a magic string.
2. **CI:** A lint will be added that grep-scans `model=Model.OPUS_4_7` and `model="claude-opus-4-7"` outside allow-listed modules and fails the build.
3. **Quarterly review:** the platform team reviews the allow-list against Langfuse cost vs. eval-quality data and prunes entries that no longer pay back.

### Updating the list

Adding or removing an entry requires:
1. An ADR addendum with the cost vs. quality data.
2. A CODEOWNERS-approved PR touching `am_llm.models.OPUS_ALLOWLIST`.
3. A budget update in the agent's `budget.yaml`.

## Consequences

- A few agents pay an explicit complexity tax (passing `__name__` to `ModelClient`) so the rest of the system stays cheap by default.
- "Just bump it to Opus" is no longer a one-line PR; it's a deliberated decision with a paper trail.

## Alternatives considered

- **Cost dashboards only, no enforcement:** rejected. Dashboards detect overspend after the fact; we want to prevent it.
- **Per-tenant model policy in DB:** rejected for v1. Adds an orthogonal axis to debug; punted to v2 once we know what tenants actually need.
