"""Shared domain types — the leaf package every other am-* package depends on."""

from am_core.base import StrictModel
from am_core.brand import BrandContext, BrandVoice
from am_core.errors import (
    AgentMarkError,
    ConfigError,
    GovernanceRejection,
    LLMSchemaError,
    MemoryError,
    PublishingError,
)
from am_core.events import EventEnvelope, EventType
from am_core.ids import (
    BrandId,
    CampaignId,
    CorrelationId,
    CreativeId,
    IdempotencyKey,
    TenantId,
    new_correlation_id,
    new_idempotency_key,
)
from am_core.settings import BaseAppSettings

__all__ = [
    "AgentMarkError",
    "BaseAppSettings",
    "BrandContext",
    "BrandId",
    "BrandVoice",
    "CampaignId",
    "ConfigError",
    "CorrelationId",
    "CreativeId",
    "EventEnvelope",
    "EventType",
    "GovernanceRejection",
    "IdempotencyKey",
    "LLMSchemaError",
    "MemoryError",
    "PublishingError",
    "StrictModel",
    "TenantId",
    "new_correlation_id",
    "new_idempotency_key",
]

__version__ = "0.0.1"
