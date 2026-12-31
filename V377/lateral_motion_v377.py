"""V377 — time-based lateral motion adapter for synchronized V161 runs.

Lateral targets and per-car lateral speed limits are explicit inputs. This
module does not infer racing lines, track widths, vehicle dimensions, or
lateral acceleration. Positive offset is right of travel direction; negative
is left, matching V375.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping, Sequence

from V161.f1_time_step_motion_engine_v161 import MotionRunV161


@dataclass(frozen=True)
class LateralTargetV377:
    timestamp_s: float
    lateral_offset_m: float


@dataclass(frozen=True)
class LateralMotionSampleV377:
    timestamp_s: float
    distance_m: float
    speed_kmh: float
    lateral_offset_m: float


@dataclass(frozen=True)
class LateralMotionRunV377:
    circuit_length_m: float
    samples_by_car: Mapping[str, tuple[LateralMotionSampleV377, ...]]
    provenance: str = "SIMULATION_GENERATED_WITH_EXPLICIT_LATERAL_TARGETS"


def _target_at_v377(targets: Sequence[LateralTargetV377], timestamp_s: float) -> float:
    if timestamp_s < targets[0].timestamp_s:
        raise ValueError("V377 target timeline must cover the first motion frame")
    for first, second in zip(targets, targets[1:]):
        if timestamp_s <= second.timestamp_s:
            span = second.timestamp_s - first.timestamp_s
            ratio = (timestamp_s - first.timestamp_s) / span
            return first.lateral_offset_m + ratio * (
                second.lateral_offset_m - first.lateral_offset_m
            )
    return targets[-1].lateral_offset_m


def evolve_lateral_motion_v377(
    run: MotionRunV161,
    targets_by_car: Mapping[str, Sequence[LateralTargetV377]],
    max_lateral_speed_mps_by_car: Mapping[str, float],
) -> LateralMotionRunV377:
    """Rate-limit each car's movement toward its time-interpolated target."""
    if run.provenance != "SIMULATION_GENERATED" or not run.frames:
        raise ValueError("V377 requires a non-empty V161 simulation run")
    car_ids = set(run.frames[0].vehicles)
    if len(car_ids) != 18 or set(targets_by_car) != car_ids or set(max_lateral_speed_mps_by_car) != car_ids:
        raise ValueError("V377 requires target and speed inputs for exactly 18 cars")
    previous_time = -1.0
    for frame in run.frames:
        if not isfinite(frame.timestamp_s) or frame.timestamp_s <= previous_time:
            raise ValueError("V377 frame timestamps must increase strictly")
        if set(frame.vehicles) != car_ids:
            raise ValueError("V377 requires the same 18 cars in every frame")
        previous_time = frame.timestamp_s

    output = {}
    for car_id in sorted(car_ids):
        targets = tuple(targets_by_car[car_id])
        if not targets:
            raise ValueError("V377 requires at least one lateral target per car")
        last_target_time = -1.0
        for target in targets:
            if not isfinite(target.timestamp_s) or not isfinite(target.lateral_offset_m):
                raise ValueError("V377 lateral targets must be finite")
            if target.timestamp_s <= last_target_time:
                raise ValueError("V377 target timestamps must increase strictly")
            last_target_time = target.timestamp_s
        speed_limit = max_lateral_speed_mps_by_car[car_id]
        if not isfinite(speed_limit) or speed_limit <= 0:
            raise ValueError("V377 lateral speed limits must be finite and positive")
        if targets[0].timestamp_s > run.frames[0].timestamp_s:
            raise ValueError("V377 target timeline must start no later than motion")

        samples = []
        current_offset = _target_at_v377(targets, run.frames[0].timestamp_s)
        previous_time = run.frames[0].timestamp_s
        for index, frame in enumerate(run.frames):
            if index:
                dt = frame.timestamp_s - previous_time
                target = _target_at_v377(targets, frame.timestamp_s)
                delta = target - current_offset
                step = min(abs(delta), speed_limit * dt)
                current_offset += step if delta >= 0 else -step
                previous_time = frame.timestamp_s
            motion = frame.vehicles[car_id]
            samples.append(LateralMotionSampleV377(
                frame.timestamp_s, motion.distance_m, motion.speed_kmh, current_offset
            ))
        output[car_id] = tuple(samples)
    return LateralMotionRunV377(run.circuit_length_m, output)


__all__ = [
    "LateralTargetV377", "LateralMotionSampleV377", "LateralMotionRunV377",
    "evolve_lateral_motion_v377",
]
