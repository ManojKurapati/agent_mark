"""Versioned Anthropic price table for USD cost attribution.

Prices are USD per 1M tokens. Update via PR; the table is versioned via the
``PRICING_TABLE_VERSION`` constant so historical Langfuse spans can be
re-priced if the table is corrected.

Source of truth: https://www.anthropic.com/pricing
"""

from __future__ import annotations

from typing import Final

from am_llm.models import Model

PRICING_TABLE_VERSION: Final[str] = "2026-01"


# Per 1M tokens, USD.
_PRICES: Final[dict[Model, dict[str, float]]] = {
    Model.OPUS_4_7: {
        "input": 15.0,
        "output": 75.0,
        "cache_write": 18.75,
        "cache_read": 1.5,
    },
    Model.HAIKU_4_5: {
        "input": 1.0,
        "output": 5.0,
        "cache_write": 1.25,
        "cache_read": 0.10,
    },
}


def compute_usd_cost(
    *,
    model: Model,
    input_tokens: int,
    output_tokens: int,
    cache_read_tokens: int = 0,
    cache_creation_tokens: int = 0,
) -> float:
    """Return the USD cost of a single Anthropic call.

    All token counts are integer; we never coerce floats here.
    """
    rates = _PRICES[model]
    return (
        rates["input"] * input_tokens
        + rates["output"] * output_tokens
        + rates["cache_write"] * cache_creation_tokens
        + rates["cache_read"] * cache_read_tokens
    ) / 1_000_000
