"""Settings caching and isolation."""

from __future__ import annotations

import pytest

from am_core import BaseAppSettings
from am_core.settings import get_settings


class _MySettings(BaseAppSettings):
    pass


def test_get_settings_is_cached(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SERVICE_NAME", "test-service")
    a = get_settings(_MySettings)
    b = get_settings(_MySettings)
    assert a is b


def test_settings_rejects_invalid_log_level(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SERVICE_NAME", "test-service")
    monkeypatch.setenv("LOG_LEVEL", "BANANA")
    get_settings.cache_clear()
    with pytest.raises(ValueError, match="log_level"):
        get_settings(_MySettings)
