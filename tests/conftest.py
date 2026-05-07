"""Shared pytest fixtures.

Most tests should NOT add fixtures here unless they are truly universal.
Per-package conftests live alongside the tests for each package.
"""

from __future__ import annotations

from collections.abc import Iterator
import os

import pytest


@pytest.fixture(autouse=True)
def _isolate_env(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Strip any AM_* / ANTHROPIC_API_KEY from the environment for each test.

    Tests that need specific env values set them explicitly via monkeypatch;
    this fixture guarantees a clean baseline so a developer's local `.env`
    cannot leak into the test process.
    """
    for key in list(os.environ):
        if key.startswith(("AM_", "ANTHROPIC_", "LANGFUSE_", "OTEL_", "POSTGRES_")):
            monkeypatch.delenv(key, raising=False)
    yield
