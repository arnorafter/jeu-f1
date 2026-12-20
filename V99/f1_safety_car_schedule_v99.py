"""V99 — explicit incident-to-Safety-Car schedule adapter.

This additive adapter prepares the existing V91 static Safety Car input from
caller-supplied, already-decided race-control intervals. It does not detect
incidents, add sporting rules, or claim live intervention in V91's lap loop.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class SafetyCarIntervalV99:
    """Inclusive race-lap interval supplied by the caller."""
    start_lap: int
    end_lap: int
    incident_id: str

    def validate(self, race_laps: int) -> None:
        if not isinstance(self.start_lap, int) or not isinstance(self.end_lap, int):
            raise ValueError("Safety Car interval laps must be integers")
        if not 1 <= self.start_lap <= self.end_lap <= race_laps:
            raise ValueError("Safety Car interval must be inside race distance")
        if not self.incident_id or not self.incident_id.strip():
            raise ValueError("Safety Car interval requires an incident ID")


@dataclass(frozen=True)
class SafetyCarScheduleV99:
    safety_car_laps: tuple[int, ...]
    source_incident_ids: tuple[str, ...]


def build_safety_car_schedule_v99(
    race_laps: int,
    intervals: Iterable[SafetyCarIntervalV99],
) -> SafetyCarScheduleV99:
    """Build the exact V91 lap tuple from explicit inclusive intervals.

    Overlapping or adjacent intervals are coalesced for the V91 input, while
    incident IDs remain in caller order for traceability. No interval means
    the existing no-Safety-Car behavior (an empty tuple).
    """
    if not isinstance(race_laps, int) or race_laps < 2:
        raise ValueError("Race distance must be an integer of at least two laps")
    supplied = tuple(intervals)
    for interval in supplied:
        interval.validate(race_laps)

    ids = tuple(item.incident_id for item in supplied)
    if len(set(ids)) != len(ids):
        raise ValueError("Safety Car incident IDs must be unique")

    merged: list[list[int]] = []
    for item in sorted(supplied, key=lambda x: (x.start_lap, x.end_lap)):
        if not merged or item.start_lap > merged[-1][1] + 1:
            merged.append([item.start_lap, item.end_lap])
        else:
            merged[-1][1] = max(merged[-1][1], item.end_lap)

    laps = tuple(lap for start, end in merged for lap in range(start, end + 1))
    return SafetyCarScheduleV99(laps, ids)


__all__ = [
    "SafetyCarIntervalV99",
    "SafetyCarScheduleV99",
    "build_safety_car_schedule_v99",
]
