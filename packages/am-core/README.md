# am-core

Shared domain types for agent-mark. **No dependencies on any other `am-*` package** — `am-core` is the leaf everything else depends on.

Contains:

- [`base`](src/am_core/base.py) — `StrictModel` base class (Pydantic v2 with `extra="forbid", frozen=True, strict=True`).
- [`ids`](src/am_core/ids.py) — typed ID newtypes (`TenantId`, `BrandId`, `CampaignId`, `CreativeId`).
- [`errors`](src/am_core/errors.py) — domain exception hierarchy.
- [`events`](src/am_core/events.py) — `EventEnvelope` (CloudEvents 1.0 shape).
- [`brand`](src/am_core/brand.py) — canonical `BrandContext` flowed through every agent.
- [`settings`](src/am_core/settings.py) — `pydantic-settings` base + `get_settings()` (the **only** sanctioned env reader).

Architectural contracts (enforced by `import-linter`):
- `am_core` MUST NOT import any other `am_*` package.
