"""@traced_agent decorator behavior."""

from __future__ import annotations

import pytest

from am_core import GovernanceRejection
from am_obs import configure_tracing, traced_agent


@pytest.fixture(autouse=True)
def _tracing_offline() -> None:
    # No OTel endpoint = spans created but not exported.
    configure_tracing(service_name="test", environment="test", otel_endpoint=None)


async def test_traced_agent_returns_value() -> None:
    @traced_agent("copy")
    async def run(x: int) -> int:
        return x * 2

    assert await run(21) == 42


async def test_traced_agent_propagates_governance_rejection() -> None:
    @traced_agent("copy")
    async def run() -> None:
        raise GovernanceRejection("banned phrase")

    with pytest.raises(GovernanceRejection, match="banned"):
        await run()


async def test_traced_agent_propagates_unexpected_error() -> None:
    @traced_agent("copy")
    async def run() -> None:
        raise ValueError("boom")

    with pytest.raises(ValueError, match="boom"):
        await run()
