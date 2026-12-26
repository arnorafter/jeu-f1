"""V212 — deterministic one-lap formation kinematics for the 18-car grid.

This is an additive kinematic kernel, not yet an adapter to the legacy V86/V91
race loop. Track length, grid gaps, time step, speed samples and duration are
mandatory caller inputs: no sporting or physical calibration is invented here.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping, Sequence


@dataclass(frozen=True)
class FormationCarFinishV212:
    car_id: str
    grid_position: int
    finish_time_s: float
    finish_progress_m: float


@dataclass(frozen=True)
class FormationLapResultV212:
    car_order: tuple[str, ...]
    track_length_m: float
    time_step_s: float
    simulated_duration_s: float
    cars: tuple[FormationCarFinishV212, ...]
    physical_lap_simulated: bool = True
    overtaking_occurred: bool = False


def _positive_finite(value: object, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite positive number")
    number = float(value)
    if not isfinite(number) or number <= 0:
        raise ValueError(f"{name} must be a finite positive number")
    return number


def simulate_formation_lap_v212(
    car_order: Sequence[str],
    *,
    track_length_m: float,
    grid_gaps_m: Sequence[float],
    speed_samples_mps: Mapping[str, Sequence[float]],
    time_step_s: float,
    max_duration_s: float,
) -> FormationLapResultV212:
    """Advance all 18 cars over one lap, enforcing the supplied grid gaps.

    Speeds are external observations/model outputs sampled once per step.
    When a car's samples run out, its final sample is held. The caller must
    provide the track length and all 17 adjacent-car gaps; no defaults exist.
    """
    order = tuple(car_order)
    if len(order) != 18 or any(not isinstance(x, str) or not x.strip() for x in order):
        raise ValueError("V212 requires exactly 18 non-empty car IDs")
    if len(set(order)) != 18:
        raise ValueError("V212 car IDs must be unique")

    track = _positive_finite(track_length_m, "track_length_m")
    dt = _positive_finite(time_step_s, "time_step_s")
    duration_limit = _positive_finite(max_duration_s, "max_duration_s")
    if len(grid_gaps_m) != 17:
        raise ValueError("V212 requires exactly 17 adjacent-car grid gaps")
    gaps = tuple(_positive_finite(x, "grid gap") for x in grid_gaps_m)
    if sum(gaps) >= track:
        raise ValueError("V212 total grid gaps must be smaller than track_length_m")

    if set(speed_samples_mps) != set(order):
        raise ValueError("V212 speed samples must cover exactly the 18 grid cars")
    speeds: dict[str, tuple[float, ...]] = {}
    for car_id in order:
        samples = speed_samples_mps[car_id]
        if not samples:
            raise ValueError(f"V212 requires at least one speed sample for {car_id}")
        speeds[car_id] = tuple(_positive_finite(x, f"speed sample for {car_id}") for x in samples)

    # Unwrapped progress retains the convoy after the pole car crosses the line.
    progress = [0.0] * 18
    for i in range(1, 18):
        progress[i] = progress[i - 1] - gaps[i - 1]
    # Each car returns to its own grid slot after travelling exactly one lap.
    finish_targets = [start + track for start in progress]

    finish_times: dict[str, float] = {}
    elapsed = 0.0
    step_index = 0
    while len(finish_times) < 18:
        if elapsed + dt > duration_limit + 1e-12:
            raise TimeoutError("V212 formation lap exceeded max_duration_s")
        previous = progress[:]
        proposed = [
            progress[i] + speeds[car_id][min(step_index, len(speeds[car_id]) - 1)] * dt
            for i, car_id in enumerate(order)
        ]
        # Process front to rear: a car may close the gap, never pass its
        # predecessor. Gaps are caller-supplied and remain fixed in metres.
        for i in range(1, 18):
            proposed[i] = min(proposed[i], proposed[i - 1] - gaps[i - 1])
        progress = proposed

        for i, car_id in enumerate(order):
            target = finish_targets[i]
            if car_id not in finish_times and previous[i] < target <= progress[i]:
                fraction = (target - previous[i]) / (progress[i] - previous[i])
                finish_times[car_id] = elapsed + fraction * dt

        elapsed += dt
        step_index += 1

    results = tuple(
        FormationCarFinishV212(
            car_id=car_id,
            grid_position=i + 1,
            finish_time_s=round(finish_times[car_id], 9),
            finish_progress_m=finish_targets[i],
        )
        for i, car_id in enumerate(order)
    )
    if any(results[i].finish_time_s > results[i + 1].finish_time_s + 1e-9
           for i in range(17)):
        raise AssertionError("V212 invariant violated: formation order changed")
    return FormationLapResultV212(
        car_order=order,
        track_length_m=track,
        time_step_s=dt,
        simulated_duration_s=round(max(x.finish_time_s for x in results), 9),
        cars=results,
    )


__all__ = [
    "FormationCarFinishV212",
    "FormationLapResultV212",
    "simulate_formation_lap_v212",
]
