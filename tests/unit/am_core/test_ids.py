"""ID generators behave correctly."""

from __future__ import annotations

from uuid import UUID

from am_core import new_correlation_id, new_idempotency_key


def test_correlation_ids_are_unique() -> None:
    ids = {new_correlation_id() for _ in range(100)}
    assert len(ids) == 100


def test_correlation_id_is_a_uuid_string() -> None:
    cid = new_correlation_id()
    # Must round-trip through UUID — ensures we're not generating something invalid.
    assert UUID(cid)


def test_idempotency_keys_are_unique() -> None:
    keys = {new_idempotency_key() for _ in range(100)}
    assert len(keys) == 100
