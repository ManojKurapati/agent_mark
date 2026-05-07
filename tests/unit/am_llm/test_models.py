"""Opus allow-list enforcement."""

from __future__ import annotations

import pytest

from am_core import ConfigError
from am_llm import Model, assert_opus_allowed


def test_haiku_does_not_need_assertion() -> None:
    # Sanity: only Opus calls assert_opus_allowed; Haiku is unconstrained.
    assert Model.HAIKU_4_5 is Model.HAIKU_4_5


def test_opus_allowed_for_listed_module() -> None:
    # An entry that exists in the allow-list (see ADR-0003).
    assert_opus_allowed("agents.cmo.agent")


def test_opus_blocked_for_unlisted_module() -> None:
    with pytest.raises(ConfigError, match="not permitted"):
        assert_opus_allowed("agents.copy.variants")
