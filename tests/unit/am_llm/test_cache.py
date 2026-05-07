"""Prompt-cache enforcement."""

from __future__ import annotations

import pytest

from am_core import ConfigError
from am_llm import require_cache_control


def test_short_string_system_prompt_is_allowed() -> None:
    require_cache_control("you are a helpful assistant")


def test_long_string_system_prompt_is_rejected() -> None:
    long_prompt = "x" * 1500
    with pytest.raises(ConfigError, match="cache_control"):
        require_cache_control(long_prompt)


def test_long_structured_prompt_with_cache_control_passes() -> None:
    blocks = [
        {"type": "text", "text": "x" * 1500, "cache_control": {"type": "ephemeral"}},
    ]
    require_cache_control(blocks)


def test_long_structured_prompt_without_cache_control_is_rejected() -> None:
    blocks = [{"type": "text", "text": "x" * 1500}]
    with pytest.raises(ConfigError, match="cache_control"):
        require_cache_control(blocks)


def test_none_system_prompt_is_allowed() -> None:
    require_cache_control(None)
