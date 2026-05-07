# ADR-0002: Event schema convention

- **Status:** Accepted
- **Date:** 2026-05-07

## Context

agent-mark publishes events between agents, workflows, and analytics consumers via Kafka. Event consumers (analytics, learning, dashboard fan-out) must be able to route, dedupe, and trace events without parsing the payload schema. Schema drift is a leading cause of production incidents in event-driven systems.

## Decision

### Envelope

Every event is wrapped in [`EventEnvelope`](../../packages/am-core/src/am_core/events.py), modeled on [CloudEvents 1.0](https://github.com/cloudevents/spec). Required fields:

- `id` — UUIDv4
- `type` — canonical string from [`EventType`](../../packages/am-core/src/am_core/events.py)
- `source` — logical producer (e.g. `agentmark.copy-agent`)
- `specversion` — frozen at `"1.0"`
- `time` — UTC timestamp
- `tenant_id`, `brand_id` — present from day one (multi-tenant retrofit is too costly to defer)
- `correlation_id` — one per workflow / API request
- `causation_id` — set when the event is the result of another event
- `idempotency_key` — for consumer dedupe

### Naming

`<domain>.<noun>.<verb>.<vN>`. Examples:

- `marketing.creative.published.v1`
- `marketing.kpi.snapshot.v1`
- `marketing.bandit.reward.v1`

Topics are 1:1 with event types (`{type}` → topic name).

### Versioning

- Additive changes (new optional fields) keep the same version.
- Breaking changes (removing/renaming fields, changing semantics) require a new major version (`v2`) topic. The old topic continues to be served for **at least one full release cycle** so consumers can migrate.
- Schema is enforced via Avro registered with the Schema Registry (Redpanda exposes one).

### Boundary rule

- **Kafka** = facts about the world. Immutable, append-only, consumed by analytics/learning/dashboard.
- **Temporal** = how we get there. Durable workflow execution.
- They never overlap. Workflows EMIT to Kafka; consumers don't drive workflows directly (a webhook into the API does).

## Consequences

- Multi-tenant from day one means a small overhead in row size and event size, but eliminates a category of retrofit bugs.
- Versioned topics mean we accept some operational complexity (multiple topics per logical stream during transitions) in exchange for safe consumer migration.

## Alternatives considered

- Dropping `causation_id`: rejected. We need causal chains for Langfuse-style debugging.
- Single topic for all events with `type` discriminator: rejected. Per-topic ACLs and retention are simpler when topics are 1:1 with types.
