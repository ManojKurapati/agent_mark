"""BrandContext validation."""

from __future__ import annotations

from pydantic import ValidationError
import pytest

from am_core import BrandContext, BrandId, BrandVoice, TenantId


def _voice() -> BrandVoice:
    return BrandVoice(
        tone_keywords=("confident", "warm"),
        forbidden_phrases=(),
        reading_level=8,
        preferred_emoji_density=0.05,
    )


def test_brand_context_minimum() -> None:
    ctx = BrandContext(
        tenant_id=TenantId("t1"),
        brand_id=BrandId("b1"),
        name="Acme",
        primary_url="https://example.com",  # type: ignore[arg-type]
        voice=_voice(),
    )
    assert ctx.name == "Acme"


def test_voice_rejects_too_high_reading_level() -> None:
    with pytest.raises(ValidationError):
        BrandVoice(
            tone_keywords=("ok",),
            reading_level=42,
            preferred_emoji_density=0.0,
        )


def test_voice_rejects_emoji_density_above_cap() -> None:
    with pytest.raises(ValidationError):
        BrandVoice(
            tone_keywords=("ok",),
            reading_level=8,
            preferred_emoji_density=0.5,
        )
