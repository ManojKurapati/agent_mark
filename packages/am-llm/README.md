# am-llm

The single chokepoint between agent-mark code and the Anthropic API.

Public surface:

- [`models`](src/am_llm/models.py) — typed model identifiers + the **allow-list** that gates Opus 4.7 usage.
- [`pricing`](src/am_llm/pricing.py) — versioned price table for cost computation.
- [`client`](src/am_llm/client.py) — `ModelClient.complete(...)` and `ModelClient.parse[T](...)` (the only place untyped JSON becomes typed Pydantic).
- [`cache`](src/am_llm/cache.py) — prompt-cache enforcement (`require_cache_control`).

**Hard rules:**

1. Agents NEVER hardcode model strings. Use `Model.OPUS_4_7` / `Model.HAIKU_4_5` from `am_llm.models`.
2. Opus is gated by an allow-list; calls outside the allow-list raise `ConfigError`. Update via ADR.
3. System prompts longer than 1024 characters MUST carry `cache_control: ephemeral`. The wrapper refuses uncached calls above that threshold.
4. Structured outputs go through `parse[T](...)` — `dict[str, Any]` is forbidden outside this module by lint rule.
