"""Prompt-cache enforcement.

Anthropic prompt caching is mandatory on all but the smallest system
prompts. ``require_cache_control`` is invoked by ``ModelClient`` before
every call; it raises ``ConfigError`` if a long system prompt is missing
``cache_control``.

The threshold (``MIN_CACHE_CONTROL_CHARS``) is conservative — caching a
short prompt costs nothing, and we'd rather be over-cached than miss the
80%+ cache-hit rate the eval suite requires.
"""

from __future__ import annotations

from typing import Any, Final, TypedDict

from am_core.errors import ConfigError

MIN_CACHE_CONTROL_CHARS: Final[int] = 1024


class CacheControl(TypedDict):
    """Anthropic ``cache_control`` block."""

    type: str  # always "ephemeral" today; "persistent" reserved for future


def require_cache_control(system: str | list[dict[str, Any]] | None) -> None:
    """Validate that long system prompts carry a ``cache_control`` marker.

    Accepts either:
    - a plain string (raw text — flagged if longer than the threshold),
    - the structured form ``[{"type": "text", "text": "...", "cache_control": {...}}, ...]``,
      in which case at least one block must declare ``cache_control`` if the
      total text length exceeds the threshold.
    - ``None``, treated as an empty system prompt (always allowed).
    """
    if system is None:
        return

    if isinstance(system, str):
        if len(system) >= MIN_CACHE_CONTROL_CHARS:
            raise ConfigError(
                f"System prompt of {len(system)} chars must use the structured "
                f"cache_control form. Pass `system=[{{'type':'text','text':...,"
                f"'cache_control':{{'type':'ephemeral'}}}}]` instead of a raw string."
            )
        return

    total_chars = sum(len(b.get("text", "")) for b in system if b.get("type") == "text")
    if total_chars < MIN_CACHE_CONTROL_CHARS:
        return

    has_cache = any("cache_control" in b for b in system)
    if not has_cache:
        raise ConfigError(
            f"System prompt of {total_chars} chars has no cache_control block. "
            f"Add `cache_control={{'type': 'ephemeral'}}` to at least one block."
        )
