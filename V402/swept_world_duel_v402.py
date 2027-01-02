"""V402 — conservative swept interval audit in the real track-frame world plane.

The relative centre follows linear interpolation between synchronized V393
poses. Circumscribed vehicle circles contain each oriented rectangle at every
heading, so an interval is certified clear only when the minimum distance of
the relative-centre segment from the origin exceeds the sum of both radii.
Intervals not proven clear remain unresolved; this module never guesses that
an unresolved interval is a collision. It is a conservative continuous-motion
guard under the explicit piecewise-linear centre-motion model, not a full
rotating-rectangle continuous collision solver.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import hypot, isfinite
from typing import Mapping

from V393.track_frame_duel_geometry_v393 import DuelGeometryAuditV393


@dataclass(frozen=True)
class SweptWorldIntervalV402:
    interval_index: int
    start_time_s: float
    end_time_s: float
    minimum_relative_centre_distance_m: float
    conservative_radius_sum_m: float
    certified_clear: bool
    sampled_overlap_at_start: bool
    sampled_overlap_at_end: bool


@dataclass(frozen=True)
class SweptWorldAuditV402:
    attacker_id: str
    defender_id: str
    intervals: tuple[SweptWorldIntervalV402, ...]
    certified_clear_interval_count: int
    unresolved_interval_count: int
    sampled_overlap_count: int
    motion_model: str = "PIECEWISE_LINEAR_WORLD_CENTRES"
    bound: str = "CIRCUMSCRIBED_CIRCLES_CONSERVATIVE"
    unresolved_policy: str = "NEVER_ASSUME_CLEAR_OR_COLLISION"


def _segment_distance_to_origin_v402(
    x0: float, y0: float, x1: float, y1: float
) -> float:
    dx, dy = x1 - x0, y1 - y0
    denominator = dx * dx + dy * dy
    t = 0.0 if denominator <= 1e-20 else max(
        0.0, min(1.0, -(x0 * dx + y0 * dy) / denominator)
    )
    return hypot(x0 + t * dx, y0 + t * dy)


def audit_swept_world_duel_v402(
    sampled: DuelGeometryAuditV393,
    *,
    vehicle_length_m_by_car: Mapping[str, float],
    vehicle_width_m_by_car: Mapping[str, float],
) -> SweptWorldAuditV402:
    """Certify only intervals whose complete relative-centre segment is clear."""
    a_id, b_id = sampled.attacker_id, sampled.defender_id
    if a_id == b_id:
        raise ValueError("V402 requires two distinct cars")
    if a_id not in sampled.world_poses_by_car or b_id not in sampled.world_poses_by_car:
        raise ValueError("V402 requires both world-pose tracks from V393")
    for cid in (a_id, b_id):
        length = vehicle_length_m_by_car.get(cid)
        width = vehicle_width_m_by_car.get(cid)
        if length is None or width is None or not isfinite(length) or not isfinite(width) or length <= 0 or width <= 0:
            raise ValueError("V402 requires finite positive dimensions for both duel cars")
    a = sampled.world_poses_by_car[a_id]
    b = sampled.world_poses_by_car[b_id]
    if len(a) < 2 or len(a) != len(b):
        raise ValueError("V402 requires at least two synchronized world poses")
    if tuple(p.timestamp_s for p in a) != tuple(p.timestamp_s for p in b):
        raise ValueError("V402 requires identical timestamps for both cars")
    ra = 0.5 * hypot(vehicle_length_m_by_car[a_id], vehicle_width_m_by_car[a_id])
    rb = 0.5 * hypot(vehicle_length_m_by_car[b_id], vehicle_width_m_by_car[b_id])
    radius_sum = ra + rb
    rows = []
    for i, (a0, a1, b0, b1) in enumerate(zip(a, a[1:], b, b[1:])):
        if a1.timestamp_s <= a0.timestamp_s:
            raise ValueError("V402 timestamps must increase strictly")
        x0, y0 = b0.x_m - a0.x_m, b0.y_m - a0.y_m
        x1, y1 = b1.x_m - a1.x_m, b1.y_m - a1.y_m
        minimum = _segment_distance_to_origin_v402(x0, y0, x1, y1)
        rows.append(SweptWorldIntervalV402(
            i, a0.timestamp_s, a1.timestamp_s, minimum, radius_sum,
            minimum > radius_sum,
            sampled.frames[i].rectangles_overlap,
            sampled.frames[i + 1].rectangles_overlap,
        ))
    clear = sum(row.certified_clear for row in rows)
    return SweptWorldAuditV402(
        a_id, b_id, tuple(rows), clear, len(rows) - clear,
        sampled.overlap_count,
    )


__all__ = [
    "SweptWorldIntervalV402", "SweptWorldAuditV402",
    "audit_swept_world_duel_v402", "_segment_distance_to_origin_v402",
]
