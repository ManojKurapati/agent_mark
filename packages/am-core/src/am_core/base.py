"""Project-wide Pydantic v2 base class.

Every domain model in agent-mark inherits from `StrictModel`. The defaults
are deliberately strict so model misuse fails loudly in tests and at the
LLM boundary, not silently in production.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class StrictModel(BaseModel):
    """Base for every domain model.

    - ``extra="forbid"`` rejects unknown fields (catches schema drift).
    - ``frozen=True`` makes instances hashable and prevents accidental mutation.
    - ``strict=True`` disables silent type coercion (e.g. ``"3"`` → ``3``).
    - ``populate_by_name=True`` lets us alias fields without breaking constructors.
    - ``validate_assignment=True`` re-validates on attribute set if a subclass
      opts out of ``frozen`` (rare; intentional escape hatch).
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        populate_by_name=True,
        validate_assignment=True,
        ser_json_inf_nan="constants",
    )
