"""V402 — adaptive world-plane temporal refinement for track-aware duel audits.

This is a sampled refinement layer, not a mathematically certified continuous
collision solver. It inserts synchronized linear samples where the relative
world-plane displacement of the designated duel pair changes by more than the
caller-supplied step. All dimensions and the refinement step remain explicit.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import ceil, hypot, isfinite
from typing import Mapping

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V393.track_frame_duel_geometry_v393 import (
    DuelGeometryAuditV393, TrackGeometryV393, _world_centre_v393,
    audit_track_frame_duel_v393,
)


@dataclass(frozen=True)
class RefinedTrackDuelAuditV402:
    audit: DuelGeometryAuditV393
    original_interval_count: int
    refined_interval_count: int
    inserted_sample_count: int
    max_relative_step_m: float
    continuous_collision_certified: bool = False
    provenance: str = "V402_ADAPTIVE_LINEAR_WORLD_PLANE_SAMPLED_REFINEMENT"


def audit_refined_track_duel_v402(
    run: LateralMotionRunV377,
    track: TrackGeometryV393,
    *,
    attacker_id: str,
    defender_id: str,
    vehicle_length_m_by_car: Mapping[str, float],
    vehicle_width_m_by_car: Mapping[str, float],
    max_relative_step_m: float,
) -> RefinedTrackDuelAuditV402:
    """Refine the pair's relative world-plane motion before the V393 SAT audit."""
    if not isfinite(max_relative_step_m) or max_relative_step_m <= 0:
        raise ValueError("V402 max_relative_step_m must be finite and positive")
    ids = set(run.samples_by_car)
    if len(ids) != 18 or attacker_id == defender_id or {attacker_id, defender_id} - ids:
        raise ValueError("V402 requires exactly 18 cars and two distinct duel participants")
    reference = run.samples_by_car[attacker_id]
    if len(reference) < 2:
        raise ValueError("V402 requires at least two synchronized source samples")
    timestamps = tuple(row.timestamp_s for row in reference)
    for car_id in ids:
        rows = run.samples_by_car[car_id]
        if tuple(row.timestamp_s for row in rows) != timestamps:
            raise ValueError("V402 requires identical synchronized timestamps for all cars")

    relative = []
    for a, b in zip(run.samples_by_car[attacker_id], run.samples_by_car[defender_id]):
        ax, ay = _world_centre_v393(track, a.distance_m, a.lateral_offset_m)
        bx, by = _world_centre_v393(track, b.distance_m, b.lateral_offset_m)
        relative.append((bx - ax, by - ay))

    subdivisions = []
    for first, second in zip(relative, relative[1:]):
        change = hypot(second[0] - first[0], second[1] - first[1])
        subdivisions.append(max(1, ceil(change / max_relative_step_m)))

    refined_by_car = {car_id: [] for car_id in ids}
    for interval, count in enumerate(subdivisions):
        first_time, second_time = timestamps[interval:interval + 2]
        for step in range(count):
            ratio = step / count
            timestamp = first_time + ratio * (second_time - first_time)
            for car_id in ids:
                first = run.samples_by_car[car_id][interval]
                second = run.samples_by_car[car_id][interval + 1]
                refined_by_car[car_id].append(LateralMotionSampleV377(
                    timestamp,
                    first.distance_m + ratio * (second.distance_m - first.distance_m),
                    first.speed_kmh + ratio * (second.speed_kmh - first.speed_kmh),
                    first.lateral_offset_m + ratio * (second.lateral_offset_m - first.lateral_offset_m),
                ))
    final_time = timestamps[-1]
    for car_id in ids:
        refined_by_car[car_id].append(run.samples_by_car[car_id][-1])
    refined = LateralMotionRunV377(run.circuit_length_m, {
        car_id: tuple(rows) for car_id, rows in refined_by_car.items()
    }, run.provenance)
    audit = audit_track_frame_duel_v393(
        refined, track, attacker_id=attacker_id, defender_id=defender_id,
        vehicle_length_m_by_car=vehicle_length_m_by_car,
        vehicle_width_m_by_car=vehicle_width_m_by_car,
    )
    original_count = len(timestamps) - 1
    return RefinedTrackDuelAuditV402(
        audit=audit,
        original_interval_count=original_count,
        refined_interval_count=sum(subdivisions),
        inserted_sample_count=sum(subdivisions) - original_count,
        max_relative_step_m=max_relative_step_m,
    )


__all__ = ["RefinedTrackDuelAuditV402", "audit_refined_track_duel_v402"]
