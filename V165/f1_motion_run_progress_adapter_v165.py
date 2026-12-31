"""V165 — adapt V161 time-stepped motion into V158 synchronized snapshots.

This is a producer bridge for explicitly parameterized SIMULATION_GENERATED
motion. It does not derive movement from lap times or V86 lap summaries.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping

from V375.lateral_path_v375 import LateralPathProfileV375

from V158.f1_runtime_progress_recorder_v158 import (
    RaceProgressRecorderV158, RuntimeCarStateV158, RuntimeSnapshotV158,
)
from V161.f1_time_step_motion_engine_v161 import MotionRunV161


@dataclass(frozen=True)
class MotionProgressResultV165:
    circuit: str
    car_ids: tuple[str, ...]
    snapshot_count: int
    tick_count: int
    completed_laps_by_car: dict[str, int]
    provenance: str
    stream: object


def record_motion_run_v165(
    circuit: str,
    car_ids: tuple[str, ...],
    run: MotionRunV161,
    *,
    lateral_profiles_by_car: Mapping[str, LateralPathProfileV375] | None = None,
) -> MotionProgressResultV165:
    """Convert each common-clock V161 frame to one complete V158 snapshot.

    V161 stores within-lap distance. A lap counter is advanced only when the
    observed distance wraps from the end of the circuit to its start. Initial
    lap numbering is 1. All 18 cars must be present in every frame.
    """
    if not circuit or not circuit.strip():
        raise ValueError("V165 requires a circuit name")
    if run.provenance != "SIMULATION_GENERATED":
        raise ValueError("V165 accepts only explicit V161 simulation provenance")
    if not isfinite(run.circuit_length_m) or run.circuit_length_m <= 0:
        raise ValueError("V165 requires a positive circuit length")
    if not run.frames:
        raise ValueError("V165 cannot record an empty motion run")
    if len(car_ids) != 18 or len(set(car_ids)) != 18:
        raise ValueError("V165 requires exactly 18 unique car IDs")

    if lateral_profiles_by_car is not None:
        if set(lateral_profiles_by_car) != set(car_ids) or len(lateral_profiles_by_car) != 18:
            raise ValueError("V165 lateral profiles must cover exactly the 18 known cars")
        for profile in lateral_profiles_by_car.values():
            if abs(profile.circuit_length_m - run.circuit_length_m) > 1e-5:
                raise ValueError("V165 lateral profile length must match the motion run")

    recorder = RaceProgressRecorderV158(
        circuit, run.circuit_length_m, car_ids, provenance=run.provenance
    )
    laps = {car_id: 1 for car_id in car_ids}
    previous_distance: dict[str, float] = {}
    previous_time = -1.0

    for frame in run.frames:
        if not isfinite(frame.timestamp_s) or frame.timestamp_s <= previous_time:
            raise ValueError("V165 frame timestamps must increase strictly")
        if set(frame.vehicles) != set(car_ids) or len(frame.vehicles) != 18:
            raise ValueError("Every V165 frame must contain exactly the 18 known cars")

        rows = []
        for car_id in car_ids:
            motion = frame.vehicles[car_id]
            distance = float(motion.distance_m)
            if not isfinite(distance) or not 0 <= distance < run.circuit_length_m:
                raise ValueError("V165 motion distance must be within the circuit lap")
            prior = previous_distance.get(car_id)
            if prior is not None and distance < prior:
                # The V161 distance is modulo circuit length; a decrease is a
                # directly observed start/finish crossing, not a lap-time guess.
                laps[car_id] += 1
            rows.append(RuntimeCarStateV158(
                car_id=car_id,
                lap=laps[car_id],
                distance_m=distance,
                speed_kmh=float(motion.speed_kmh),
                throttle_pct=float(motion.throttle_pct),
                brake_pct=float(motion.brake_pct),
                lateral_error_m=float(motion.lateral_error_m),
                lateral_offset_m=(
                    lateral_profiles_by_car[car_id].offset_at(distance)
                    if lateral_profiles_by_car is not None else None
                ),
            ))
        recorder.record_snapshot(RuntimeSnapshotV158(frame.timestamp_s, tuple(rows)))
        previous_distance = {
            car_id: float(frame.vehicles[car_id].distance_m) for car_id in car_ids
        }
        previous_time = frame.timestamp_s

    stream = recorder.build_stream()
    return MotionProgressResultV165(
        circuit=circuit,
        car_ids=car_ids,
        snapshot_count=len(run.frames),
        tick_count=len(stream.ticks),
        completed_laps_by_car=dict(laps),
        provenance=run.provenance,
        stream=stream,
    )


__all__ = ["MotionProgressResultV165", "record_motion_run_v165"]
