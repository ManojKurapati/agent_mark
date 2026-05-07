"""USD cost computation."""

from __future__ import annotations

import math

from am_llm import Model, compute_usd_cost


def test_haiku_input_cost() -> None:
    # 1M input tokens on Haiku 4.5 = $1.00
    cost = compute_usd_cost(
        model=Model.HAIKU_4_5,
        input_tokens=1_000_000,
        output_tokens=0,
    )
    assert math.isclose(cost, 1.0)


def test_opus_output_cost() -> None:
    # 1M output tokens on Opus 4.7 = $75.00
    cost = compute_usd_cost(
        model=Model.OPUS_4_7,
        input_tokens=0,
        output_tokens=1_000_000,
    )
    assert math.isclose(cost, 75.0)


def test_cache_read_is_cheaper_than_input() -> None:
    # Cache reads must always be cheaper than fresh input (otherwise caching
    # has no economic motivation).
    fresh = compute_usd_cost(model=Model.HAIKU_4_5, input_tokens=1_000_000, output_tokens=0)
    cached = compute_usd_cost(
        model=Model.HAIKU_4_5,
        input_tokens=0,
        output_tokens=0,
        cache_read_tokens=1_000_000,
    )
    assert cached < fresh
