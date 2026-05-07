"""Typed identifier newtypes.

Each ID is a ``NewType`` over ``str`` so the type checker prevents
mixing (e.g., passing a ``CampaignId`` where a ``BrandId`` is expected).
At runtime they remain plain strings, so they serialize cleanly in JSON,
Pydantic, and SQL.
"""

from __future__ import annotations

from typing import NewType
import uuid

TenantId = NewType("TenantId", str)
BrandId = NewType("BrandId", str)
CampaignId = NewType("CampaignId", str)
CreativeId = NewType("CreativeId", str)
PromptVersionId = NewType("PromptVersionId", str)

# Cross-cutting tracing/idempotency identifiers.
CorrelationId = NewType("CorrelationId", str)
CausationId = NewType("CausationId", str)
IdempotencyKey = NewType("IdempotencyKey", str)


def new_correlation_id() -> CorrelationId:
    """Generate a fresh UUIDv4-based correlation id (one per workflow / API request)."""
    return CorrelationId(str(uuid.uuid4()))


def new_idempotency_key() -> IdempotencyKey:
    """Generate a fresh idempotency key.

    Callers that can derive a deterministic key (e.g. content hash) SHOULD do so
    instead of using this helper — see ``services/api/routers/campaigns.py``.
    """
    return IdempotencyKey(str(uuid.uuid4()))
