"""V355 — validated projection of the 18-car V91 field into V87 race control.

This is an integration adapter, not a physical Safety Car simulation. It
preserves the authoritative V91 lap-progress and elapsed-time ordering and
exposes the V87 queue frame. It does not invent Safety Car speed, spatial
distance, catch-up behavior, queue gaps, restart release, or overtaking rules.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence

from f1_integrated_race_engine_v91 import RaceStandingV91
from f1_safety_car_control_v87 import SCFrame, SafetyCarControllerV87, SCCar


@dataclass(frozen=True)
class SafetyCarQueueProjectionV355:
    source_lap: int
    frame: SCFrame
    ordered_progress_laps: tuple[tuple[str, float], ...]
    ordered_elapsed_s: tuple[tuple[str, float], ...]
    note: str


def project_safety_car_queue_v355(
    standings: Sequence[RaceStandingV91],
) -> SafetyCarQueueProjectionV355:
    """Project one complete V91 lap snapshot into the existing V87 queue order.

    All 18 cars must be present exactly once and belong to the same source lap.
    V91's fractional progress and cumulative elapsed time are passed unchanged
    to V87. This creates a race-control ordering projection only; it does not
    move cars, compress spatial gaps, calculate SC pace, or modify race physics.
    """
    rows = tuple(standings)
    if len(rows) != 18:
        raise ValueError("V355 requires exactly 18 V91 standings rows")
    laps = {row.lap for row in rows}
    if len(laps) != 1:
        raise ValueError("V355 snapshot must contain exactly one source lap")
    source_lap = next(iter(laps))
    if isinstance(source_lap, bool) or not isinstance(source_lap, int) or source_lap < 1:
        raise ValueError("V355 source lap must be a positive integer")

    ids = [row.car_id for row in rows]
    if any(not isinstance(car_id, str) or not car_id.strip() for car_id in ids):
        raise ValueError("V355 car IDs must be non-empty strings")
    if len(set(ids)) != 18:
        raise ValueError("V355 snapshot must contain 18 unique car IDs")

    cars: list[SCCar] = []
    for row in rows:
        completed = row.completed_laps
        progress = row.progress_laps
        elapsed = row.elapsed_s
        if isinstance(completed, bool) or not isinstance(completed, int) or completed < 0:
            raise ValueError("V355 completed_laps must be a non-negative integer")
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)
               for v in (progress, elapsed)):
            raise ValueError("V355 progress and elapsed time must be finite numbers")
        if progress < 0 or progress > completed + 1 or elapsed < 0:
            raise ValueError("V355 contains an invalid progress or elapsed-time value")
        cars.append(SCCar(
            car_id=row.car_id,
            completed_laps=completed,
            elapsed_s=float(elapsed),
            retired=False,
            progress_laps=float(progress),
        ))

    controller = SafetyCarControllerV87()
    controller.deploy(cars)
    frame = controller.form_queue(cars)
    ordered_ids = frame.ordered_car_ids
    by_id = {row.car_id: row for row in rows}
    return SafetyCarQueueProjectionV355(
        source_lap=source_lap,
        frame=frame,
        ordered_progress_laps=tuple((car_id, float(by_id[car_id].progress_laps))
                                    for car_id in ordered_ids),
        ordered_elapsed_s=tuple((car_id, float(by_id[car_id].elapsed_s))
                                for car_id in ordered_ids),
        note=(
            "V355 projects the authoritative 18-car V91 snapshot into V87 "
            "race-control order. Queue state is logical only: no physical "
            "Safety Car pace, spatial compression, car movement, restart "
            "reordering, or new sporting rule is implemented."
        ),
    )


__all__ = ["SafetyCarQueueProjectionV355", "project_safety_car_queue_v355"]
