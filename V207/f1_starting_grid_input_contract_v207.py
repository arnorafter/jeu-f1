"""V207 — strict input contract for the V187 18-car starting grid.

This is validation-only: it does not add formation-lap, light, reaction,
launch, false-start, penalty, or timing rules.
"""
from __future__ import annotations

from collections.abc import Sequence

from f1_starting_grid_v187 import (
    StartingGridSlotV187,
    StartingGridV187,
    build_starting_grid_v187,
)


def _validated_ids(values: Sequence[str], label: str) -> tuple[str, ...]:
    if isinstance(values, (str, bytes)):
        raise ValueError(f"V207 {label} must be a sequence of 18 car ID strings")
    try:
        result = tuple(values)
    except TypeError as exc:
        raise ValueError(f"V207 {label} must be a sequence of 18 car ID strings") from exc
    if len(result) != 18:
        raise ValueError(f"V207 {label} must contain exactly 18 car IDs")
    if any(not isinstance(value, str) or not value.strip() for value in result):
        raise ValueError(f"V207 {label} must contain only non-empty strings")
    if any(value != value.strip() for value in result):
        raise ValueError(f"V207 {label} must not contain surrounding whitespace")
    if len(set(result)) != 18:
        raise ValueError(f"V207 {label} must contain 18 unique car IDs")
    return result


def build_starting_grid_v207(
    qualifying_order: Sequence[str], expected_car_ids: Sequence[str]
) -> StartingGridV187:
    """Validate raw IDs strictly, then preserve V187's qualifying order."""
    order = _validated_ids(qualifying_order, "qualifying order")
    expected = _validated_ids(expected_car_ids, "expected roster")
    if set(order) != set(expected):
        raise ValueError("V207 qualifying order must match the expected roster exactly")
    return build_starting_grid_v187(order, expected)


def validate_starting_grid_v207(
    grid: StartingGridV187, expected_car_ids: Sequence[str]
) -> None:
    """Reject malformed slot types before applying the canonical V187 checks."""
    expected = _validated_ids(expected_car_ids, "expected roster")
    if not isinstance(grid, StartingGridV187):
        raise ValueError("V207 grid must be a StartingGridV187 instance")
    if not isinstance(grid.slots, tuple) or len(grid.slots) != 18:
        raise ValueError("V207 grid must contain exactly 18 tuple slots")
    for slot in grid.slots:
        if not isinstance(slot, StartingGridSlotV187):
            raise ValueError("V207 grid slots must be StartingGridSlotV187 instances")
        if isinstance(slot.position, bool) or not isinstance(slot.position, int):
            raise ValueError("V207 grid positions must be integers, not booleans")
        if not isinstance(slot.car_id, str) or not slot.car_id.strip():
            raise ValueError("V207 grid car IDs must be non-empty strings")
        if slot.car_id != slot.car_id.strip():
            raise ValueError("V207 grid car IDs must not contain surrounding whitespace")
    grid.validate(expected)


__all__ = ["build_starting_grid_v207", "validate_starting_grid_v207"]
