"""V187 — deterministic construction of the 18-car starting grid.

This layer only transfers an already ordered qualifying classification to grid
slots. It does not invent grid penalties, formation-lap rules, launch response,
start incidents, or starting-light timing.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class StartingGridSlotV187:
    position: int
    car_id: str


@dataclass(frozen=True)
class StartingGridV187:
    slots: tuple[StartingGridSlotV187, ...]
    source: str = "QUALIFYING_CLASSIFICATION"

    def validate(self, expected_car_ids: Sequence[str]) -> None:
        expected = tuple(expected_car_ids)
        if len(expected) != 18 or len(set(expected)) != 18 or any(not x.strip() for x in expected):
            raise ValueError("V187 requires exactly 18 unique expected car IDs")
        if self.source != "QUALIFYING_CLASSIFICATION":
            raise ValueError("V187 grid source must be the qualifying classification")
        if len(self.slots) != 18:
            raise ValueError("V187 starting grid must contain exactly 18 slots")
        positions = tuple(slot.position for slot in self.slots)
        car_ids = tuple(slot.car_id for slot in self.slots)
        if positions != tuple(range(1, 19)):
            raise ValueError("V187 grid positions must be contiguous from 1 to 18")
        if len(set(car_ids)) != 18:
            raise ValueError("V187 starting grid contains duplicate car IDs")
        if set(car_ids) != set(expected):
            raise ValueError("V187 starting grid must contain every expected car exactly once")


def build_starting_grid_v187(
    qualifying_order: Sequence[str], expected_car_ids: Sequence[str]
) -> StartingGridV187:
    """Map the authoritative qualifying order to positions 1–18 without re-ranking."""
    order = tuple(qualifying_order)
    if len(order) != 18:
        raise ValueError("V187 qualifying order must contain exactly 18 cars")
    grid = StartingGridV187(tuple(
        StartingGridSlotV187(position=i, car_id=car_id)
        for i, car_id in enumerate(order, start=1)
    ))
    grid.validate(expected_car_ids)
    return grid


__all__ = ["StartingGridSlotV187", "StartingGridV187", "build_starting_grid_v187"]
