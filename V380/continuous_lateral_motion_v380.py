"""V380 — continuous-time-step lateral tracking with explicit dynamics limits.

V380 tracks a desired V379 lateral solution using caller-supplied maximum
lateral speed and acceleration. It preserves synchronized timestamps and
returns both positions and diagnostic lateral velocities. This is a bounded
1D lateral controller, not a full vehicle dynamics or collision solver.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite, sqrt
from typing import Mapping

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377


@dataclass(frozen=True)
class LateralDynamicsSampleV380:
    timestamp_s: float
    lateral_offset_m: float
    lateral_velocity_mps: float


@dataclass(frozen=True)
class ContinuousLateralRunV380:
    run: LateralMotionRunV377
    dynamics_by_car: Mapping[str, tuple[LateralDynamicsSampleV380, ...]]
    max_tracking_error_m: float
    provenance: str = "BOUNDED_CONTINUOUS_LATERAL_TRACKING"


def track_lateral_solution_v380(
    source_run: LateralMotionRunV377,
    desired_run: LateralMotionRunV377,
    *,
    max_lateral_speed_mps_by_car: Mapping[str, float],
    max_lateral_accel_mps2_by_car: Mapping[str, float],
    initial_lateral_velocity_mps_by_car: Mapping[str, float] | None = None,
) -> ContinuousLateralRunV380:
    """Track desired offsets with speed and acceleration caps on each time step.

    Desired offsets come from a V379 geometric resolution. The controller
    computes a braking-aware desired velocity using sqrt(2*a*distance), then
    limits the velocity change to a*dt and the absolute speed to the supplied
    per-car cap. The integration clamps the final step to avoid crossing the
    desired offset.
    """
    if source_run.provenance != "SIMULATION_GENERATED_WITH_EXPLICIT_LATERAL_TARGETS":
        raise ValueError("V380 source requires V377 lateral-motion provenance")
    if desired_run.provenance != "SIMULATION_GENERATED_WITH_EXPLICIT_LATERAL_TARGETS":
        raise ValueError("V380 desired run requires V377 lateral-motion provenance")
    ids = set(source_run.samples_by_car)
    if len(ids) != 18 or set(desired_run.samples_by_car) != ids:
        raise ValueError("V380 requires matching streams for exactly 18 cars")
    if abs(source_run.circuit_length_m - desired_run.circuit_length_m) > 1e-6:
        raise ValueError("V380 source and desired circuit lengths must match")
    if set(max_lateral_speed_mps_by_car) != ids or set(max_lateral_accel_mps2_by_car) != ids:
        raise ValueError("V380 requires speed and acceleration limits for every car")
    if initial_lateral_velocity_mps_by_car is not None and set(initial_lateral_velocity_mps_by_car) != ids:
        raise ValueError("V380 initial velocities must cover every car when supplied")

    ordered_ids = sorted(ids)
    reference = source_run.samples_by_car[ordered_ids[0]]
    if not reference:
        raise ValueError("V380 cannot process empty streams")
    timestamps = tuple(row.timestamp_s for row in reference)
    if any(not isfinite(t) for t in timestamps):
        raise ValueError("V380 timestamps must be finite")
    if any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("V380 timestamps must increase strictly")

    for cid in ordered_ids:
        src = source_run.samples_by_car[cid]
        dst = desired_run.samples_by_car[cid]
        if tuple(x.timestamp_s for x in src) != timestamps or tuple(x.timestamp_s for x in dst) != timestamps:
            raise ValueError("V380 requires identical synchronized timestamps")
        if any(not isfinite(x.distance_m) or not isfinite(x.lateral_offset_m) for x in src + dst):
            raise ValueError("V380 positions must be finite")
        vmax = max_lateral_speed_mps_by_car[cid]
        amax = max_lateral_accel_mps2_by_car[cid]
        v0 = 0.0 if initial_lateral_velocity_mps_by_car is None else initial_lateral_velocity_mps_by_car[cid]
        if not isfinite(vmax) or not isfinite(amax) or not isfinite(v0) or vmax <= 0 or amax <= 0 or abs(v0) > vmax:
            raise ValueError("V380 speed/acceleration limits and initial velocity are invalid")

    result_rows = {cid: [] for cid in ordered_ids}
    dynamics = {cid: [] for cid in ordered_ids}
    max_error = 0.0
    for cid in ordered_ids:
        src = source_run.samples_by_car[cid]
        dst = desired_run.samples_by_car[cid]
        vmax = max_lateral_speed_mps_by_car[cid]
        amax = max_lateral_accel_mps2_by_car[cid]
        velocity = 0.0 if initial_lateral_velocity_mps_by_car is None else initial_lateral_velocity_mps_by_car[cid]
        position = src[0].lateral_offset_m
        for index, (source, desired) in enumerate(zip(src, dst)):
            if index:
                dt = source.timestamp_s - src[index - 1].timestamp_s
                error = desired.lateral_offset_m - position
                if abs(error) <= 1e-12:
                    target_velocity = 0.0
                else:
                    target_speed = min(vmax, sqrt(2.0 * amax * abs(error)))
                    target_velocity = target_speed if error > 0 else -target_speed
                delta_v = max(-amax * dt, min(amax * dt, target_velocity - velocity))
                next_velocity = max(-vmax, min(vmax, velocity + delta_v))
                displacement = (velocity + next_velocity) * 0.5 * dt
                if error != 0 and displacement * error > 0 and abs(displacement) >= abs(error):
                    position = desired.lateral_offset_m
                    next_velocity = 0.0
                else:
                    position += displacement
                velocity = next_velocity
            error_now = abs(desired.lateral_offset_m - position)
            max_error = max(max_error, error_now)
            result_rows[cid].append(LateralMotionSampleV377(
                source.timestamp_s, source.distance_m, source.speed_kmh, position
            ))
            dynamics[cid].append(LateralDynamicsSampleV380(
                source.timestamp_s, position, velocity
            ))

    output = LateralMotionRunV377(
        source_run.circuit_length_m,
        {cid: tuple(rows) for cid, rows in result_rows.items()},
    )
    return ContinuousLateralRunV380(
        output, {cid: tuple(rows) for cid, rows in dynamics.items()}, max_error
    )


__all__ = [
    "LateralDynamicsSampleV380", "ContinuousLateralRunV380",
    "track_lateral_solution_v380",
]
