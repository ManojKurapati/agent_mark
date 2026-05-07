"""Domain exception hierarchy.

All exceptions raised by agent-mark code SHOULD be subclasses of
``AgentMarkError``. This lets observability middleware (see
``am_obs``) classify failures without string matching.
"""

from __future__ import annotations


class AgentMarkError(Exception):
    """Root of the agent-mark exception hierarchy."""


class ConfigError(AgentMarkError):
    """Misconfiguration detected at startup or first use."""


class LLMSchemaError(AgentMarkError):
    """An LLM response failed to parse against its expected Pydantic model.

    Raised by ``am_llm.parse_response[T]`` only. Catching this is the
    sanctioned pattern for retrying with stricter prompts; never swallow.
    """


class GovernanceRejection(AgentMarkError):
    """The Governance layer (hook or agent) rejected an action.

    Workflows MUST treat this as terminal for the affected step and emit
    a ``governance.decision.v1`` event before propagating.
    """


class MemoryError(AgentMarkError):
    """Failure in the memory subsystem (short / long / semantic)."""


class PublishingError(AgentMarkError):
    """Failure in a publishing platform integration."""


class HumanApprovalTimeout(AgentMarkError):
    """A HITL approval signal did not arrive within the configured window."""
