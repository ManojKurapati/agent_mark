"""EventEnvelope shape and serialization."""

from __future__ import annotations

from datetime import UTC, datetime

from pydantic import Field

from am_core import (
    BrandId,
    EventEnvelope,
    EventType,
    StrictModel,
    TenantId,
    new_correlation_id,
    new_idempotency_key,
)


class _CopyGenerated(StrictModel):
    creative_id: str = Field(min_length=1)
    word_count: int


def _envelope() -> EventEnvelope[_CopyGenerated]:
    return EventEnvelope[_CopyGenerated](
        type=EventType.COPY_GENERATED_V1,
        source="agentmark.copy-agent",
        time=datetime.now(UTC),
        tenant_id=TenantId("tenant-test"),
        brand_id=BrandId("brand-test"),
        correlation_id=new_correlation_id(),
        idempotency_key=new_idempotency_key(),
        data=_CopyGenerated(creative_id="cr_1", word_count=42),
    )


def test_envelope_round_trips() -> None:
    e1 = _envelope()
    e2 = EventEnvelope[_CopyGenerated].model_validate(e1.model_dump())
    assert e1 == e2


def test_envelope_specversion_is_frozen() -> None:
    e = _envelope()
    assert e.specversion == "1.0"


def test_envelope_carries_tenant_and_brand() -> None:
    # ADR-0002: every envelope must have tenant_id + brand_id from day one.
    e = _envelope()
    assert e.tenant_id == "tenant-test"
    assert e.brand_id == "brand-test"
