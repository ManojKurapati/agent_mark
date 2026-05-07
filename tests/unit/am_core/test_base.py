"""StrictModel honors the project-wide Pydantic defaults."""

from __future__ import annotations

from pydantic import Field, ValidationError
import pytest

from am_core import StrictModel


class _Sample(StrictModel):
    name: str = Field(min_length=1)
    count: int


def test_strict_model_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        _Sample.model_validate({"name": "ok", "count": 1, "rogue": "x"})


def test_strict_model_is_frozen() -> None:
    instance = _Sample(name="ok", count=1)
    with pytest.raises(ValidationError):
        instance.name = "mutated"  # type: ignore[misc]


def test_strict_model_does_not_coerce_types() -> None:
    # strict=True: a string "1" must NOT be silently coerced to int.
    with pytest.raises(ValidationError):
        _Sample.model_validate({"name": "ok", "count": "1"})


def test_strict_model_is_hashable_when_frozen() -> None:
    a = _Sample(name="ok", count=1)
    b = _Sample(name="ok", count=1)
    assert hash(a) == hash(b)
    assert {a, b} == {a}
