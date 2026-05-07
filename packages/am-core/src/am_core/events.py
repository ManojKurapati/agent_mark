"""``EventEnvelope`` — the canonical wire format for every Kafka event.

Modeled on the CloudEvents 1.0 spec (https://github.com/cloudevents/spec).
Every domain event in agent-mark is wrapped in an envelope so that
consumers (analytics, learning, dashboard fan-out) can route, dedupe,
and trace events without parsing the payload schema.

**This shape is part of the public contract** between producers and
consumers and is versioned per topic. Breaking changes require a new
major version (``v2``) topic; the old topic must continue to be served
for one full release cycle.
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Generic, TypeVar
from uuid import UUID, uuid4

from pydantic import Field

from am_core.base import StrictModel
from am_core.ids import (
    BrandId,
    CausationId,
    CorrelationId,
    IdempotencyKey,
    TenantId,
)

PayloadT = TypeVar("PayloadT", bound=StrictModel)


class EventType(StrEnum):
    """Canonical event-type strings.

    Naming convention: ``<domain>.<noun>.<verb>.<vN>``. Adding a new event
    requires an ADR if it crosses package boundaries.
    """

    CREATIVE_PUBLISHED_V1 = "marketing.creative.published.v1"
    KPI_SNAPSHOT_V1 = "marketing.kpi.snapshot.v1"
    ENGAGEMENT_EVENT_V1 = "marketing.engagement.event.v1"
    BANDIT_REWARD_V1 = "marketing.bandit.reward.v1"
    GOVERNANCE_DECISION_V1 = "marketing.governance.decision.v1"
    COPY_GENERATED_V1 = "marketing.copy.generated.v1"


class EventEnvelope(StrictModel, Generic[PayloadT]):
    """CloudEvents 1.0-compatible envelope.

    Producers MUST set ``tenant_id``, ``brand_id``, ``correlation_id``, and
    ``idempotency_key``. ``causation_id`` is optional but SHOULD be set
    when the event is the result of another event (lets us reconstruct
    causal chains in Langfuse).
    """

    # CloudEvents core attributes
    id: UUID = Field(default_factory=uuid4)
    type: EventType
    source: str = Field(
        description="Logical producer, e.g. 'agentmark.copy-agent'.",
        min_length=1,
        max_length=128,
    )
    specversion: str = Field(default="1.0", frozen=True)
    time: datetime
    datacontenttype: str = Field(default="application/json", frozen=True)

    # agent-mark extensions (CloudEvents allows arbitrary extension attributes;
    # these names are SCREAMING_SNAKE_CASE in JSON via the field aliases below).
    tenant_id: TenantId
    brand_id: BrandId
    correlation_id: CorrelationId
    causation_id: CausationId | None = None
    idempotency_key: IdempotencyKey

    # Payload
    data: PayloadT
