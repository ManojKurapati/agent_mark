# Architecture Decision Records

Format: [MADR](https://adr.github.io/madr/) (Markdown Any Decision Records).

## Index

- [ADR-0001: Engineering standards & stack](ADR-0001-engineering-standards.md)
- [ADR-0002: Event schema convention](ADR-0002-event-schema.md)
- [ADR-0003: Model routing & Opus allow-list](ADR-0003-model-routing.md)

## When to write an ADR

Required for:
- Adding a new external dependency or service
- Adding a new agent
- Changing a shared event schema
- Changing the Opus allow-list (`am_llm.models.OPUS_ALLOWLIST`)
- Changing memory architecture (short / long / semantic split, vector store, embedding model)

Not required for:
- Bug fixes
- Internal refactors that don't cross package boundaries
- Adding tests
