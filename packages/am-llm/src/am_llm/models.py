"""Typed model identifiers + Opus allow-list.

Hardcoded model strings are forbidden in agent code. Use this enum.

The Opus 4.7 allow-list is the **single source of truth** for which agents
may call Opus. Adding a new entry requires an ADR. A CI lint will be added
that grep-scans for ``model=Model.OPUS_4_7`` outside the allow-listed
modules.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Final

from am_core.errors import ConfigError


class Model(StrEnum):
    """Concrete model identifiers used by agent-mark.

    Values are the exact Anthropic model IDs.
    """

    OPUS_4_7 = "claude-opus-4-7"
    HAIKU_4_5 = "claude-haiku-4-5-20251001"


# Modules permitted to invoke Opus 4.7. Each entry must be justified by an
# ADR; the rationale is recorded next to the entry.
OPUS_ALLOWLIST: Final[frozenset[str]] = frozenset(
    {
        "agents.cmo.agent",  # ADR-0003: orchestration planning needs deep reasoning
        "agents.strategy.agent",  # ADR-0003: campaign strategy synthesis
        "agents.governance.agent",  # ADR-0003: high-stakes brand/legal review
        "agents.learning.agent",  # ADR-0003: pattern extraction from analytics
        "agents.copy.hooks",  # ADR-0003: hook generation only; variants use Haiku
        # Test escape hatches — never used in production code paths.
        "tests.unit.am_llm.test_models",
        "tests.unit.am_llm.test_client",
    }
)


def assert_opus_allowed(caller_module: str) -> None:
    """Raise ``ConfigError`` if ``caller_module`` is not on the Opus allow-list.

    Called by ``ModelClient`` whenever ``Model.OPUS_4_7`` is requested. The
    caller is expected to pass ``__name__`` so we can match against the
    static allow-list.
    """
    if caller_module not in OPUS_ALLOWLIST:
        raise ConfigError(
            f"Module '{caller_module}' is not permitted to use {Model.OPUS_4_7.value}. "
            f"Either use {Model.HAIKU_4_5.value} or add an ADR-justified entry to "
            f"OPUS_ALLOWLIST in am_llm.models."
        )
