"""V404 — adaptive continuous-time oriented-rectangle clearance bound.

For each interval, interpolate world centres linearly and headings by the
shortest angular arc. At each subinterval midpoint, compute the separating
axis gap of the two oriented rectangles. The gap is reduced by a conservative
bound on how far any rectangle point can move from the midpoint (centre
translation plus corner rotation). A subinterval is clear only if the
remaining lower bound is strictly positive. Otherwise it stays unresolved.
This is a proof under the stated interpolation model, not arbitrary dynamics.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import atan2, cos, hypot, isfinite, pi, sin
from typing import Mapping

from V393.track_frame_duel_geometry_v393 import DuelGeometryAuditV393


@dataclass(frozen=True)
class SweptRectIntervalV404:
    interval_index: int
    start_time_s: float
    end_time_s: float
    minimum_midpoint_sat_gap_m: float
    motion_bound_m: float
    certified_clear: bool
    midpoint_overlap_detected: bool
    subdivisions: int


@dataclass(frozen=True)
class SweptRectAuditV404:
    attacker_id: str
    defender_id: str
    intervals: tuple[SweptRectIntervalV404, ...]
    certified_clear_interval_count: int
    unresolved_interval_count: int
    sampled_overlap_count: int
    motion_model: str = "LINEAR_CENTRES_AND_SHORTEST_ARC_HEADINGS"
    proof: str = "MIDPOINT_SAT_GAP_MINUS_TRANSLATION_AND_ROTATION_BOUND"


def _angle(x: float, y: float) -> float:
    return atan2(y, x)


def _wrap(delta: float) -> float:
    return (delta + pi) % (2 * pi) - pi


def _pose(a, b, u: float):
    x = a.x_m + u * (b.x_m - a.x_m)
    y = a.y_m + u * (b.y_m - a.y_m)
    aa, ab = _angle(a.heading_x, a.heading_y), _angle(b.heading_x, b.heading_y)
    theta = aa + u * _wrap(ab - aa)
    return x, y, theta


def _sat_gap(pa, pb, la, wa, lb, wb) -> float:
    ax, ay, ta = pa
    bx, by, tb = pb
    delta = (bx - ax, by - ay)
    axes = ((cos(ta), sin(ta)), (-sin(ta), cos(ta)),
            (cos(tb), sin(tb)), (-sin(tb), cos(tb)))
    best = float("-inf")
    for ux, uy in axes:
        projected = abs(delta[0] * ux + delta[1] * uy)
        ra = la / 2 * abs(ux * cos(ta) + uy * sin(ta)) + wa / 2 * abs(-ux * sin(ta) + uy * cos(ta))
        rb = lb / 2 * abs(ux * cos(tb) + uy * sin(tb)) + wb / 2 * abs(-ux * sin(tb) + uy * cos(tb))
        best = max(best, projected - ra - rb)
    return best


def audit_swept_rectangles_v404(
    sampled: DuelGeometryAuditV393, *,
    vehicle_length_m_by_car: Mapping[str, float],
    vehicle_width_m_by_car: Mapping[str, float],
    max_subdivisions: int = 64,
) -> SweptRectAuditV404:
    a_id, b_id = sampled.attacker_id, sampled.defender_id
    if a_id == b_id or a_id not in sampled.world_poses_by_car or b_id not in sampled.world_poses_by_car:
        raise ValueError("V404 requires two distinct cars with world poses")
    if not isinstance(max_subdivisions, int) or max_subdivisions < 1 or max_subdivisions > 4096:
        raise ValueError("V404 max_subdivisions must be an integer from 1 to 4096")
    dimensions = []
    for cid in (a_id, b_id):
        length, width = vehicle_length_m_by_car.get(cid), vehicle_width_m_by_car.get(cid)
        if length is None or width is None or not isfinite(length) or not isfinite(width) or length <= 0 or width <= 0:
            raise ValueError("V404 requires finite positive dimensions for both cars")
        dimensions.append((length, width, hypot(length / 2, width / 2)))
    a, b = sampled.world_poses_by_car[a_id], sampled.world_poses_by_car[b_id]
    if len(a) < 2 or len(a) != len(b) or tuple(p.timestamp_s for p in a) != tuple(p.timestamp_s for p in b):
        raise ValueError("V404 requires synchronized pose sequences with at least two samples")
    rows = []
    for i, (a0, a1, b0, b1) in enumerate(zip(a, a[1:], b, b[1:])):
        dt = a1.timestamp_s - a0.timestamp_s
        if not isfinite(dt) or dt <= 0:
            raise ValueError("V404 timestamps must increase strictly")
        # A fixed subdivision grid is deterministic; each cell has its own
        # midpoint SAT gap and a Lipschitz bound for all points in that cell.
        certified = True
        min_gap = float("inf")
        worst_bound = 0.0
        used = max_subdivisions
        for j in range(max_subdivisions):
            u0, u1 = j / max_subdivisions, (j + 1) / max_subdivisions
            um = (u0 + u1) / 2
            pa, pb = _pose(a0, a1, um), _pose(b0, b1, um)
            gap = _sat_gap(pa, pb, *dimensions[0][:2], *dimensions[1][:2])
            ca0, ca1 = _pose(a0, a1, u0), _pose(a0, a1, u1)
            cb0, cb1 = _pose(b0, b1, u0), _pose(b0, b1, u1)
            half = (u1 - u0) / 2
            translation = half * (hypot(a1.x_m-a0.x_m, a1.y_m-a0.y_m) + hypot(b1.x_m-b0.x_m, b1.y_m-b0.y_m))
            da = abs(_wrap(_angle(a1.heading_x,a1.heading_y)-_angle(a0.heading_x,a0.heading_y)))
            db = abs(_wrap(_angle(b1.heading_x,b1.heading_y)-_angle(b0.heading_x,b0.heading_y)))
            rotation = 2 * dimensions[0][2] * sin(da * half / 2) + 2 * dimensions[1][2] * sin(db * half / 2)
            bound = translation + rotation
            min_gap = min(min_gap, gap)
            worst_bound = max(worst_bound, bound)
            if gap <= bound:
                certified = False
        rows.append(SweptRectIntervalV404(i, a0.timestamp_s, a1.timestamp_s,
                                          min_gap, worst_bound, certified, min_gap <= 0.0, used))
    clear = sum(r.certified_clear for r in rows)
    return SweptRectAuditV404(a_id, b_id, tuple(rows), clear, len(rows)-clear,
                              sampled.overlap_count)


__all__ = ["SweptRectIntervalV404", "SweptRectAuditV404", "audit_swept_rectangles_v404"]
