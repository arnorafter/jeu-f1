"""V380 — continuous-time rate limiter for lateral target streams.

V380 takes a proposed V377 lateral stream (for example, the V379 geometric
resolution) and enforces caller-supplied per-car lateral speed limits between
adjacent synchronized samples. It does not invent acceleration, vehicle
dimensions, track limits, or a target trajectory.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377


@dataclass(frozen=True)
class LateralRateViolationV380:
    timestamp_s: float
    car_id: str
    requested_delta_m: float
    allowed_delta_m: float
    residual_delta_m: float


@dataclass(frozen=True)
class ContinuousLateralRunV380:
    run: LateralMotionRunV377
    max_observed_lateral_speed_mps_by_car: Mapping[str, float]
    violations: tuple[LateralRateViolationV380, ...]
    adjusted_samples: int
    provenance: str = "RATE_LIMITED_EXPLICIT_LATERAL_STREAM"


def enforce_lateral_speed_limits_v380(
    proposed_run: LateralMotionRunV377,
    *,
    max_lateral_speed_mps_by_car: Mapping[str, float],
) -> ContinuousLateralRunV380:
    """Rate-limit changes between samples, preserving the initial offset.

    When a target change exceeds the permitted delta for an interval, the
    output advances only by the permitted amount and records the residual.
    That residual is not silently discarded: callers can feed a later target
    stream or inspect the violation report.
    """
    if proposed_run.provenance != "SIMULATION_GENERATED_WITH_EXPLICIT_LATERAL_TARGETS":
        raise ValueError("V380 requires explicit V377 lateral-stream provenance")
    ids = set(proposed_run.samples_by_car)
    if len(ids) != 18 or set(max_lateral_speed_mps_by_car) != ids:
        raise ValueError("V380 requires speed limits for exactly 18 cars")
    ordered = sorted(ids)
    reference = proposed_run.samples_by_car[ordered[0]]
    if not reference:
        raise ValueError("V380 cannot process empty streams")
    timestamps = tuple(row.timestamp_s for row in reference)
    if any(not isfinite(t) for t in timestamps):
        raise ValueError("V380 timestamps must be finite")
    if any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("V380 timestamps must increase strictly")

    for cid in ordered:
        limit = max_lateral_speed_mps_by_car[cid]
        if not isfinite(limit) or limit <= 0:
            raise ValueError("V380 lateral speed limits must be finite and positive")
        rows = proposed_run.samples_by_car[cid]
        if tuple(row.timestamp_s for row in rows) != timestamps:
            raise ValueError("V380 requires identical synchronized timestamps")
        if any(not isfinite(row.distance_m) or not isfinite(row.speed_kmh)
               or not isfinite(row.lateral_offset_m) for row in rows):
            raise ValueError("V380 motion samples must be finite")

    output = {}
    observed = {}
    violations = []
    adjusted = 0
    for cid in ordered:
        source_rows = proposed_run.samples_by_car[cid]
        limit = max_lateral_speed_mps_by_car[cid]
        result = [source_rows[0]]
        car_max = 0.0
        for previous, target in zip(source_rows, source_rows[1:]):
            dt = target.timestamp_s - previous.timestamp_s
            requested = target.lateral_offset_m - previous.lateral_offset_m
            allowed = limit * dt
            applied = max(-allowed, min(allowed, requested))
            actual = previous.lateral_offset_m + applied
            car_max = max(car_max, abs(applied) / dt)
            if abs(actual - target.lateral_offset_m) > 1e-12:
                adjusted += 1
                violations.append(LateralRateViolationV380(
                    target.timestamp_s, cid, requested, allowed,
                    target.lateral_offset_m - actual,
                ))
            result.append(LateralMotionSampleV377(
                target.timestamp_s, target.distance_m, target.speed_kmh, actual
            ))
        output[cid] = tuple(result)
        observed[cid] = car_max

    rate_limited_run = LateralMotionRunV377(proposed_run.circuit_length_m, output)
    return ContinuousLateralRunV380(rate_limited_run, observed, tuple(violations), adjusted)


__all__ = [
    "LateralRateViolationV380", "ContinuousLateralRunV380",
    "enforce_lateral_speed_limits_v380",
]
