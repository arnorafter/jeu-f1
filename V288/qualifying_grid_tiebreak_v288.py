"""V288 — sporting qualifying order and 18-car grid tie-break.

Consumes observed attempts already validated by V286. For equal best lap times,
the driver who completed that exact time earlier in the session ranks first.
The timestamp is elapsed monotonic session time, in seconds.
"""
from __future__ import annotations

import math
from typing import Any, Iterable

from V286.qualifying_attempt_ledger_v286 import build_qualifying_timing_table_v286
from V187.f1_starting_grid_v187 import build_starting_grid_v187

VERSION = "V288"


def _session_time(value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("V288 completed_at_s must be a finite non-negative session time")
    number = float(value)
    if not math.isfinite(number) or number < 0:
        raise ValueError("V288 completed_at_s must be a finite non-negative session time")
    return number


def build_qualifying_grid_v288(
    session: str,
    expected_driver_ids: Iterable[str],
    observed_attempts: Iterable[dict[str, Any]],
) -> dict[str, Any]:
    """Validate observed laps, rank fastest laps, then apply earliest-achieved tie-break.

    Every attempt must carry completed_at_s. It is measured from the start of
    the relevant Q1 or Q2 session, not a wall-clock timestamp. The 18-car grid
    is refused if any official driver has no observed timed lap.
    """
    attempts = list(observed_attempts)
    roster = list(expected_driver_ids)
    # V286 remains the source of truth for roster, sector and lap validation.
    table = build_qualifying_timing_table_v286(session, roster, attempts)

    best_by_driver: dict[str, dict[str, Any]] = {}
    for attempt in attempts:
        if not isinstance(attempt, dict):
            raise ValueError("V288 each observed attempt must be a mapping")
        completed_at = _session_time(attempt.get("completed_at_s"))
        driver_id = attempt["driver_id"]
        lap_time = round(float(attempt["lap_time_s"]), 9)
        candidate = {**attempt, "completed_at_s": completed_at, "lap_time_s": lap_time}
        previous = best_by_driver.get(driver_id)
        if previous is None or (lap_time, completed_at) < (
            previous["lap_time_s"], previous["completed_at_s"]
        ):
            best_by_driver[driver_id] = candidate

    classified = list(best_by_driver.values())
    if len(classified) != 18:
        raise ValueError(
            "V288 cannot build the official 18-car grid until all 18 drivers have an observed timed lap"
        )

    by_lap: dict[float, list[dict[str, Any]]] = {}
    for row in classified:
        by_lap.setdefault(row["lap_time_s"], []).append(row)
    for lap_time, tied in by_lap.items():
        if len(tied) > 1:
            achieved = [row["completed_at_s"] for row in tied]
            if len(set(achieved)) != len(achieved):
                raise ValueError(
                    f"V288 cannot resolve equal {lap_time:.9f}s laps: completion timestamps are identical"
                )

    ordered = sorted(
        classified,
        key=lambda row: (row["lap_time_s"], row["completed_at_s"]),
    )
    drivers = [
        {
            "position": position,
            "driver_id": row["driver_id"],
            "attempt_id": row["attempt_id"],
            "lap_time_s": row["lap_time_s"],
            "completed_at_s": row["completed_at_s"],
        }
        for position, row in enumerate(ordered, start=1)
    ]
    grid = build_starting_grid_v187(
        [row["driver_id"] for row in drivers],
        roster,
    )
    return {
        "version": VERSION,
        "session": session,
        "tie_break_rule": "earliest_completed_equal_lap_first",
        "completion_time_basis": "monotonic_seconds_from_session_start",
        "drivers": drivers,
        "starting_grid": [
            {"position": slot.position, "car_id": slot.car_id}
            for slot in grid.slots
        ],
        "source_timing_table_version": table["version"],
        "classified_driver_count": len(drivers),
    }


__all__ = ["VERSION", "build_qualifying_grid_v288"]
