"""V381 — explicit phase coordinator for a complete overtake scenario.

The coordinator validates an authored four-phase timeline and builds a V377
desired lateral run for the two named participants. It does not decide whether
an overtake is legal/successful, infer a racing line, or supply vehicle/track
constants. Feed its output to V380, then audit the resulting envelopes in V378.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping, Sequence

from V377.lateral_motion_v377 import (
    LateralMotionRunV377, LateralTargetV377, LateralMotionSampleV377,
)

PHASE_SEQUENCE_V381 = ("approach", "side_by_side", "exit", "return")


@dataclass(frozen=True)
class OvertakePhaseWindowV381:
    phase: str
    start_time_s: float
    end_time_s: float


@dataclass(frozen=True)
class OvertakePlanV381:
    attacker_id: str
    defender_id: str
    phases: tuple[OvertakePhaseWindowV381, ...]
    lateral_targets_by_car: Mapping[str, tuple[LateralTargetV377, ...]]


@dataclass(frozen=True)
class OvertakeTargetRunV381:
    run: LateralMotionRunV377
    attacker_id: str
    defender_id: str
    phases: tuple[OvertakePhaseWindowV381, ...]
    provenance: str = "EXPLICIT_OVERTAKE_PHASE_TARGETS"


def _interpolate_v381(points: Sequence[LateralTargetV377], timestamp_s: float) -> float:
    for first, second in zip(points, points[1:]):
        if timestamp_s <= second.timestamp_s:
            ratio = (timestamp_s - first.timestamp_s) / (second.timestamp_s - first.timestamp_s)
            return first.lateral_offset_m + ratio * (second.lateral_offset_m - first.lateral_offset_m)
    return points[-1].lateral_offset_m


def build_overtake_target_run_v381(
    source_run: LateralMotionRunV377,
    plan: OvertakePlanV381,
) -> OvertakeTargetRunV381:
    """Apply explicit attacker/defender target profiles over four ordered phases."""
    if source_run.provenance != "SIMULATION_GENERATED_WITH_EXPLICIT_LATERAL_TARGETS":
        raise ValueError("V381 requires a V377 simulation run")
    ids = set(source_run.samples_by_car)
    if len(ids) != 18 or plan.attacker_id == plan.defender_id:
        raise ValueError("V381 requires 18 cars and two distinct participants")
    if plan.attacker_id not in ids or plan.defender_id not in ids:
        raise ValueError("V381 participants must exist in the source run")
    if tuple(window.phase for window in plan.phases) != PHASE_SEQUENCE_V381:
        raise ValueError("V381 phases must be approach, side_by_side, exit, return")
    if set(plan.lateral_targets_by_car) != {plan.attacker_id, plan.defender_id}:
        raise ValueError("V381 requires explicit target profiles for both participants")

    ordered_ids = sorted(ids)
    reference = source_run.samples_by_car[ordered_ids[0]]
    if not reference:
        raise ValueError("V381 cannot process empty motion streams")
    timestamps = tuple(row.timestamp_s for row in reference)
    if any(not isfinite(t) for t in timestamps) or any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("V381 source timestamps must be finite and strictly increasing")
    if any(tuple(row.timestamp_s for row in source_run.samples_by_car[cid]) != timestamps for cid in ids):
        raise ValueError("V381 requires synchronized 18-car streams")

    for index, window in enumerate(plan.phases):
        if not isfinite(window.start_time_s) or not isfinite(window.end_time_s) or window.end_time_s <= window.start_time_s:
            raise ValueError("V381 phase windows must have finite positive duration")
        if index and abs(plan.phases[index - 1].end_time_s - window.start_time_s) > 1e-9:
            raise ValueError("V381 phase windows must be contiguous and ordered")
    if abs(plan.phases[0].start_time_s - timestamps[0]) > 1e-9 or abs(plan.phases[-1].end_time_s - timestamps[-1]) > 1e-9:
        raise ValueError("V381 phase timeline must cover the complete source run")

    output = {cid: list(source_run.samples_by_car[cid]) for cid in ids}
    for cid in (plan.attacker_id, plan.defender_id):
        points = tuple(plan.lateral_targets_by_car[cid])
        if len(points) < 2:
            raise ValueError("V381 participant profiles require at least two target points")
        point_times = tuple(point.timestamp_s for point in points)
        if any(not isfinite(t) or not isfinite(p.lateral_offset_m) for t, p in zip(point_times, points)):
            raise ValueError("V381 target points must be finite")
        if any(b <= a for a, b in zip(point_times, point_times[1:])):
            raise ValueError("V381 target timestamps must increase strictly")
        if point_times[0] > timestamps[0] or point_times[-1] < timestamps[-1]:
            raise ValueError("V381 target profiles must cover the complete source run")
        output[cid] = [
            LateralMotionSampleV377(row.timestamp_s, row.distance_m, row.speed_kmh,
                                    _interpolate_v381(points, row.timestamp_s))
            for row in source_run.samples_by_car[cid]
        ]

    run = LateralMotionRunV377(
        source_run.circuit_length_m,
        {cid: tuple(rows) for cid, rows in output.items()},
    )
    return OvertakeTargetRunV381(run, plan.attacker_id, plan.defender_id, plan.phases)


__all__ = [
    "PHASE_SEQUENCE_V381", "OvertakePhaseWindowV381", "OvertakePlanV381",
    "OvertakeTargetRunV381", "build_overtake_target_run_v381",
]
