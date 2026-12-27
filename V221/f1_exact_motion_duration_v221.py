"""V221 — exact-duration guard around the V161 fixed-step motion solver.

V161 currently computes int(duration_s / dt_s) steps. This adapter refuses
non-integral horizons before that truncation can silently shorten a run, then
checks the returned frame count, clock endpoint and 18-car membership.
It adds no dynamics, calibration, or sporting rule.
"""
from __future__ import annotations

from math import isclose, isfinite
from numbers import Real
from typing import Sequence

from f1_time_step_motion_engine_v161 import (
    CarDynamicsV161,
    MotionRunV161,
    TrackProfileV161,
    simulate_motion_v161,
)


def simulate_exact_motion_v221(
    track: TrackProfileV161,
    cars: Sequence[CarDynamicsV161],
    *,
    duration_s: float,
    dt_s: float = 0.05,
    max_lateral_error_m: float = 0.0,
) -> MotionRunV161:
    """Run V161 only when the requested horizon is exactly representable in steps."""
    if not isinstance(duration_s, Real) or isinstance(duration_s, bool) or not isfinite(float(duration_s)) or duration_s <= 0:
        raise ValueError("V221 duration must be finite and positive")
    if not isinstance(dt_s, Real) or isinstance(dt_s, bool) or not isfinite(float(dt_s)) or not 0 < dt_s <= 0.25:
        raise ValueError("V221 timestep must be finite and in (0, 0.25]")
    steps = round(float(duration_s) / float(dt_s))
    if steps < 1 or not isclose(
        steps * float(dt_s), float(duration_s), rel_tol=0.0, abs_tol=1e-9
    ):
        raise ValueError(
            "V221 duration must be an exact multiple of dt_s; refusing a truncated motion horizon"
        )
    ids = tuple(car.car_id for car in cars)
    if len(ids) != 18 or len(set(ids)) != 18:
        raise ValueError("V221 requires exactly 18 unique car IDs")

    run = simulate_motion_v161(
        track,
        cars,
        duration_s=float(duration_s),
        dt_s=float(dt_s),
        max_lateral_error_m=max_lateral_error_m,
    )
    if len(run.frames) != steps + 1:
        raise AssertionError("V221 V161 frame count does not match the requested exact horizon")
    if not run.frames or not isclose(
        run.frames[-1].timestamp_s, float(duration_s), rel_tol=0.0, abs_tol=1e-9
    ):
        raise AssertionError("V221 V161 final timestamp does not match the requested horizon")
    expected = set(ids)
    for index, frame in enumerate(run.frames):
        if set(frame.vehicles) != expected:
            raise AssertionError("V221 every motion frame must contain the exact 18 cars")
        expected_time = round(index * float(dt_s), 9)
        if not isclose(frame.timestamp_s, expected_time, rel_tol=0.0, abs_tol=1e-9):
            raise AssertionError("V221 motion clock is not a continuous fixed-step sequence")
    return run


__all__ = ["simulate_exact_motion_v221"]
