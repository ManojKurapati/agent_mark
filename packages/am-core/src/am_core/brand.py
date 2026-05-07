"""``BrandContext`` — the canonical brand object passed to every agent.

A single ``BrandContext`` flows through every agent in a campaign. Each
agent reads the fields relevant to it; none mutate it. New agents must
not invent their own brand schema — extend this one (with an ADR).
"""

from __future__ import annotations

from pydantic import Field, HttpUrl

from am_core.base import StrictModel
from am_core.ids import BrandId, TenantId


class BrandVoice(StrictModel):
    """Lightweight voice descriptor used by Copy / Design / Governance.

    The full brand book lives in semantic memory (RAG); this struct holds
    only the fields agents read inline (system-prompt cache friendly).
    """

    tone_keywords: tuple[str, ...] = Field(min_length=1, max_length=12)
    forbidden_phrases: tuple[str, ...] = Field(default=())
    reading_level: int = Field(ge=4, le=16, description="Approximate Flesch-Kincaid grade.")
    preferred_emoji_density: float = Field(ge=0.0, le=0.2)


class BrandContext(StrictModel):
    """Canonical brand context for a single tenant/brand pair."""

    tenant_id: TenantId
    brand_id: BrandId
    name: str = Field(min_length=1, max_length=128)
    primary_url: HttpUrl
    voice: BrandVoice
    competitor_domains: tuple[str, ...] = Field(default=())
    banned_topics: tuple[str, ...] = Field(default=())
