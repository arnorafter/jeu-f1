"""V393 — map Frenet duel positions onto an explicit 2D track centreline.

V377 lateral offsets are track-relative, not Cartesian. V387 treated the
(longitudinal distance, lateral offset) pair as a flat plane, which is not
geometrically correct in a corner. V393 converts each sample to world-plane
coordinates using caller-supplied centreline points, estimates vehicle heading
from the transformed trajectory, and audits the two oriented car rectangles.

Positive lateral offset remains RIGHT of travel direction (V375/V377 contract).
No circuit geometry, vehicle dimensions, contact threshold, or track boundary is
invented. Inside/outside is reported only where the supplied centreline has a
measurable turn. This module does not assign fault or right-of-way.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import cos, hypot, isfinite, sin
from typing import Mapping, Sequence

from V377.lateral_motion_v377 import LateralMotionRunV377


@dataclass(frozen=True)
class TrackCentrelinePointV393:
    distance_m: float
    x_m: float
    y_m: float
    width_right_m: float | None = None
    width_left_m: float | None = None


@dataclass(frozen=True)
class TrackGeometryV393:
    circuit_length_m: float
    points: tuple[TrackCentrelinePointV393, ...]


@dataclass(frozen=True)
class WorldCarPoseV393:
    timestamp_s: float
    car_id: str
    x_m: float
    y_m: float
    heading_x: float
    heading_y: float
    lateral_offset_m: float


@dataclass(frozen=True)
class DuelGeometryFrameV393:
    timestamp_s: float
    attacker_id: str
    defender_id: str
    centre_distance_m: float
    separation_margin_m: float
    longitudinal_overlap: bool
    lateral_overlap: bool
    rectangles_overlap: bool
    attacker_track_edge_margin_m: float | None
    defender_track_edge_margin_m: float | None
    attacker_within_track: bool | None
    defender_within_track: bool | None
    attacker_wheels_outside_track: int | None
    defender_wheels_outside_track: int | None
    turn_direction: str
    inside_car_id: str | None
    outside_car_id: str | None
    provenance: str = "EXPLICIT_TRACK_CENTRELINE_WORLD_PLANE_ORIENTED_RECTANGLES"


@dataclass(frozen=True)
class DuelGeometryAuditV393:
    attacker_id: str
    defender_id: str
    frames: tuple[DuelGeometryFrameV393, ...]
    world_poses_by_car: Mapping[str, tuple[WorldCarPoseV393, ...]]
    checked_timestamps: int
    overlap_count: int
    unresolved_heading_count: int = 0
    provenance: str = "V393_EXPLICIT_CENTRELINE_AND_VEHICLE_DIMENSIONS"


def _unit_v393(x: float, y: float) -> tuple[float, float]:
    magnitude = hypot(x, y)
    if not isfinite(magnitude) or magnitude <= 1e-10:
        raise ValueError("V393 cannot derive a non-degenerate track tangent or vehicle heading")
    return x / magnitude, y / magnitude


def _point_at_v393(track: TrackGeometryV393, distance_m: float) -> tuple[float, float]:
    length = track.circuit_length_m
    d = distance_m % length
    points = track.points
    for i, first in enumerate(points):
        second = points[(i + 1) % len(points)]
        s0 = first.distance_m
        s1 = second.distance_m if i + 1 < len(points) else length
        if s0 <= d <= s1:
            ratio = (d - s0) / (s1 - s0)
            return (
                first.x_m + ratio * (second.x_m - first.x_m),
                first.y_m + ratio * (second.y_m - first.y_m),
            )
    raise ValueError("V393 centreline interpolation failed")


def _tangent_at_v393(track: TrackGeometryV393, distance_m: float) -> tuple[float, float]:
    gaps = [
        (track.points[(i + 1) % len(track.points)].distance_m
         if i + 1 < len(track.points) else track.circuit_length_m)
        - p.distance_m
        for i, p in enumerate(track.points)
    ]
    epsilon = min(gaps) * 0.25
    before = _point_at_v393(track, distance_m - epsilon)
    after = _point_at_v393(track, distance_m + epsilon)
    return _unit_v393(after[0] - before[0], after[1] - before[1])


def _turn_sign_v393(track: TrackGeometryV393, distance_m: float) -> int:
    gaps = [
        (track.points[(i + 1) % len(track.points)].distance_m
         if i + 1 < len(track.points) else track.circuit_length_m)
        - p.distance_m
        for i, p in enumerate(track.points)
    ]
    epsilon = min(gaps) * 0.5
    before = _tangent_at_v393(track, distance_m - epsilon)
    after = _tangent_at_v393(track, distance_m + epsilon)
    cross = before[0] * after[1] - before[1] * after[0]
    if abs(cross) <= 1e-8:
        return 0
    return 1 if cross > 0 else -1


def _world_centre_v393(track: TrackGeometryV393, distance_m: float,
                       lateral_offset_m: float) -> tuple[float, float]:
    x, y = _point_at_v393(track, distance_m)
    tx, ty = _tangent_at_v393(track, distance_m)
    # Positive lateral is right of travel direction, as defined in V377.
    return x + lateral_offset_m * ty, y - lateral_offset_m * tx



def _track_widths_at_v393(track: TrackGeometryV393, distance_m: float) -> tuple[float, float] | None:
    points = track.points
    if all(p.width_right_m is None and p.width_left_m is None for p in points):
        return None
    if any(p.width_right_m is None or p.width_left_m is None for p in points):
        raise ValueError("V393 track widths must be supplied for every centreline point or none")
    d = distance_m % track.circuit_length_m
    for i, first in enumerate(points):
        second = points[(i + 1) % len(points)]
        s0 = first.distance_m
        s1 = second.distance_m if i + 1 < len(points) else track.circuit_length_m
        if s0 <= d <= s1:
            ratio = (d - s0) / (s1 - s0)
            return (first.width_right_m + ratio * (second.width_right_m - first.width_right_m), first.width_left_m + ratio * (second.width_left_m - first.width_left_m))
    raise ValueError("V393 track-width interpolation failed")


def _wheels_outside_track_v393(
    track: TrackGeometryV393, station_m: float, lateral_offset_m: float,
    heading: tuple[float, float], wheelbase_m: float, wheel_track_m: float,
) -> int | None:
    """Count wheel centres beyond the gameplay edges in the local track frame.

    Wheelbase and axle track are explicit inputs; overall body dimensions are
    not silently substituted.
    The count is diagnostic evidence only; this function does not impose a
    general off-track prohibition or decide sporting consequences.
    """
    widths = _track_widths_at_v393(track, station_m)
    if widths is None:
        return None
    tangent = _tangent_at_v393(track, station_m)
    right_axis = (tangent[1], -tangent[0])
    forward, lateral = _axes_v393(heading)
    forward_along_track = forward[0] * tangent[0] + forward[1] * tangent[1]
    outside = 0
    for longitudinal_sign in (-1.0, 1.0):
        wheel_station = station_m + longitudinal_sign * wheelbase_m / 2.0 * forward_along_track
        wheel_widths = _track_widths_at_v393(track, wheel_station)
        if wheel_widths is None:
            return None
        width_right, width_left = wheel_widths
        for lateral_sign in (-1.0, 1.0):
            wheel_offset = (
                longitudinal_sign * wheelbase_m / 2.0
                * (forward[0] * right_axis[0] + forward[1] * right_axis[1])
                + lateral_sign * wheel_track_m / 2.0
                * (lateral[0] * right_axis[0] + lateral[1] * right_axis[1])
            )
            wheel_lateral = lateral_offset_m + wheel_offset
            if wheel_lateral > width_right or wheel_lateral < -width_left:
                outside += 1
    return outside


def _track_edge_margin_v393(track: TrackGeometryV393, station_m: float, lateral_offset_m: float, heading: tuple[float, float], vehicle_length_m: float, vehicle_width_m: float) -> float | None:
    widths = _track_widths_at_v393(track, station_m)
    if widths is None:
        return None
    width_right, width_left = widths
    tangent = _tangent_at_v393(track, station_m)
    right_axis = (tangent[1], -tangent[0])
    half_extent = _project_radius_v393(right_axis, heading, vehicle_length_m / 2.0, vehicle_width_m / 2.0)
    right_margin = width_right - (lateral_offset_m + half_extent)
    left_margin = width_left - (-lateral_offset_m + half_extent)
    return min(right_margin, left_margin)


def _axes_v393(heading: tuple[float, float]) -> tuple[tuple[float, float], tuple[float, float]]:
    return heading, (-heading[1], heading[0])


def _project_radius_v393(axis: tuple[float, float], heading: tuple[float, float],
                         half_length: float, half_width: float) -> float:
    forward, lateral = _axes_v393(heading)
    return (
        half_length * abs(axis[0] * forward[0] + axis[1] * forward[1])
        + half_width * abs(axis[0] * lateral[0] + axis[1] * lateral[1])
    )


def _axis_margin_v393(
    axis: tuple[float, float], delta: tuple[float, float],
    heading_a: tuple[float, float], heading_b: tuple[float, float],
    length_a: float, width_a: float, length_b: float, width_b: float,
) -> float:
    projected = abs(delta[0] * axis[0] + delta[1] * axis[1])
    return projected - _project_radius_v393(axis, heading_a, length_a / 2, width_a / 2) - _project_radius_v393(
        axis, heading_b, length_b / 2, width_b / 2
    )


def audit_track_frame_duel_v393(
    run: LateralMotionRunV377,
    track: TrackGeometryV393,
    *,
    attacker_id: str,
    defender_id: str,
    vehicle_length_m_by_car: Mapping[str, float],
    vehicle_width_m_by_car: Mapping[str, float],
    wheelbase_m_by_car: Mapping[str, float] | None = None,
    wheel_track_m_by_car: Mapping[str, float] | None = None,
) -> DuelGeometryAuditV393:
    """Audit one two-car duel in Cartesian coordinates derived from a track map."""
    if run.provenance != "SIMULATION_GENERATED_WITH_EXPLICIT_LATERAL_TARGETS":
        raise ValueError("V393 requires explicit V377 lateral-motion provenance")
    ids = set(run.samples_by_car)
    if len(ids) != 18 or attacker_id == defender_id or {attacker_id, defender_id} - ids:
        raise ValueError("V393 requires exactly 18 cars and two distinct duel participants")
    if set(vehicle_length_m_by_car) != ids or set(vehicle_width_m_by_car) != ids:
        raise ValueError("V393 requires explicit length and width for all 18 cars")
    if not isfinite(track.circuit_length_m) or track.circuit_length_m <= 0:
        raise ValueError("V393 track length must be finite and positive")
    if abs(track.circuit_length_m - run.circuit_length_m) > 1e-6:
        raise ValueError("V393 track and motion circuit lengths must match")
    points = track.points
    if len(points) < 3 or points[0].distance_m != 0:
        raise ValueError("V393 centreline needs at least three points and must start at distance zero")
    if any(not all(isfinite(v) for v in (p.distance_m, p.x_m, p.y_m)) for p in points):
        raise ValueError("V393 centreline coordinates must be finite")
    if any(b.distance_m <= a.distance_m for a, b in zip(points, points[1:])):
        raise ValueError("V393 centreline distances must increase strictly")
    if points[-1].distance_m >= track.circuit_length_m:
        raise ValueError("V393 centreline points must lie within one lap")
    if any(hypot(points[(i + 1) % len(points)].x_m - p.x_m,
                 points[(i + 1) % len(points)].y_m - p.y_m) <= 1e-8
           for i, p in enumerate(points)):
        raise ValueError("V393 centreline must not contain zero-length consecutive segments")
    width_presence = tuple(p.width_right_m is not None and p.width_left_m is not None for p in points)
    if any(width_presence) and not all(width_presence):
        raise ValueError("V393 track widths must be supplied for every centreline point or none")
    for p in points:
        if p.width_right_m is not None and (not isfinite(p.width_right_m) or not isfinite(p.width_left_m) or p.width_right_m <= 0 or p.width_left_m <= 0):
            raise ValueError("V393 track widths must be finite and positive")
    if (wheelbase_m_by_car is None) != (wheel_track_m_by_car is None):
        raise ValueError("V393 wheelbase and wheel-track maps must be supplied together")
    if wheelbase_m_by_car is not None and (set(wheelbase_m_by_car) != ids or set(wheel_track_m_by_car) != ids):
        raise ValueError("V393 requires wheelbase and wheel-track values for all 18 cars")
    for cid in ids:
        length, width = vehicle_length_m_by_car[cid], vehicle_width_m_by_car[cid]
        if wheelbase_m_by_car is not None:
            wb, wt = wheelbase_m_by_car[cid], wheel_track_m_by_car[cid]
            if not isfinite(wb) or not isfinite(wt) or wb <= 0 or wt <= 0:
                raise ValueError("V393 wheelbase and wheel-track values must be finite and positive")
        if not isfinite(length) or not isfinite(width) or length <= 0 or width <= 0:
            raise ValueError("V393 vehicle dimensions must be finite and positive")

    reference = run.samples_by_car[attacker_id]
    if len(reference) < 2:
        raise ValueError("V393 needs at least two timestamps to estimate vehicle headings")
    timestamps = tuple(r.timestamp_s for r in reference)
    if any(not isfinite(t) for t in timestamps) or any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("V393 timestamps must be finite and strictly increasing")

    centres: dict[str, list[tuple[float, float]]] = {cid: [] for cid in ids}
    for cid in ids:
        rows = run.samples_by_car[cid]
        if tuple(r.timestamp_s for r in rows) != timestamps:
            raise ValueError("V393 requires identical synchronized timestamps for all cars")
        for row in rows:
            if not all(isfinite(v) for v in (row.distance_m, row.lateral_offset_m, row.speed_kmh)):
                raise ValueError("V393 motion samples must be finite")
            centres[cid].append(_world_centre_v393(track, row.distance_m, row.lateral_offset_m))

    poses: dict[str, tuple[WorldCarPoseV393, ...]] = {}
    for cid in ids:
        rows = run.samples_by_car[cid]
        world = centres[cid]
        car_poses = []
        for i, (row, (x, y)) in enumerate(zip(rows, world)):
            lo, hi = max(0, i - 1), min(len(rows) - 1, i + 1)
            heading = _unit_v393(world[hi][0] - world[lo][0], world[hi][1] - world[lo][1])
            car_poses.append(WorldCarPoseV393(row.timestamp_s, cid, x, y, *heading, row.lateral_offset_m))
        poses[cid] = tuple(car_poses)

    frames = []
    for i, timestamp in enumerate(timestamps):
        a, b = poses[attacker_id][i], poses[defender_id][i]
        ha, hb = (a.heading_x, a.heading_y), (b.heading_x, b.heading_y)
        delta = (b.x_m - a.x_m, b.y_m - a.y_m)
        common_tangent = _tangent_at_v393(track, run.samples_by_car[attacker_id][i].distance_m)
        common_normal = (-common_tangent[1], common_tangent[0])
        axes = (*_axes_v393(ha), *_axes_v393(hb))
        margins = tuple(_axis_margin_v393(
            axis, delta, ha, hb,
            vehicle_length_m_by_car[attacker_id], vehicle_width_m_by_car[attacker_id],
            vehicle_length_m_by_car[defender_id], vehicle_width_m_by_car[defender_id],
        ) for axis in axes)
        longitudinal_margin = _axis_margin_v393(
            common_tangent, delta, ha, hb,
            vehicle_length_m_by_car[attacker_id], vehicle_width_m_by_car[attacker_id],
            vehicle_length_m_by_car[defender_id], vehicle_width_m_by_car[defender_id],
        )
        lateral_margin = _axis_margin_v393(
            common_normal, delta, ha, hb,
            vehicle_length_m_by_car[attacker_id], vehicle_width_m_by_car[attacker_id],
            vehicle_length_m_by_car[defender_id], vehicle_width_m_by_car[defender_id],
        )
        station_a = run.samples_by_car[attacker_id][i].distance_m
        station_b = run.samples_by_car[defender_id][i].distance_m
        edge_a = _track_edge_margin_v393(track, station_a, a.lateral_offset_m, ha, vehicle_length_m_by_car[attacker_id], vehicle_width_m_by_car[attacker_id])
        edge_b = _track_edge_margin_v393(track, station_b, b.lateral_offset_m, hb, vehicle_length_m_by_car[defender_id], vehicle_width_m_by_car[defender_id])
        wheels_a = None if wheelbase_m_by_car is None else _wheels_outside_track_v393(track, station_a, a.lateral_offset_m, ha, wheelbase_m_by_car[attacker_id], wheel_track_m_by_car[attacker_id])
        wheels_b = None if wheelbase_m_by_car is None else _wheels_outside_track_v393(track, station_b, b.lateral_offset_m, hb, wheelbase_m_by_car[defender_id], wheel_track_m_by_car[defender_id])
        turn_a = _turn_sign_v393(track, station_a)
        turn_b = _turn_sign_v393(track, station_b)
        # A pair spanning a bend transition has no single defensible inside side.
        turn = turn_a if turn_a == turn_b else 0
        turn_direction = "left" if turn > 0 else "right" if turn < 0 else "straight_or_unresolved"
        inside_id = outside_id = None
        if turn:
            score_a = -turn * a.lateral_offset_m
            score_b = -turn * b.lateral_offset_m
            if abs(score_a - score_b) > 1e-8:
                inside_id, outside_id = (
                    (attacker_id, defender_id) if score_a > score_b
                    else (defender_id, attacker_id)
                )
        frames.append(DuelGeometryFrameV393(
            timestamp, attacker_id, defender_id, hypot(*delta), max(margins),
            longitudinal_margin <= 0, lateral_margin <= 0, max(margins) <= 0,
            edge_a, edge_b, None if edge_a is None else edge_a >= 0,
            None if edge_b is None else edge_b >= 0,
            wheels_a, wheels_b, turn_direction, inside_id, outside_id,
        ))
    return DuelGeometryAuditV393(
        attacker_id, defender_id, tuple(frames), poses, len(timestamps),
        sum(frame.rectangles_overlap for frame in frames),
    )


__all__ = [
    "TrackCentrelinePointV393", "TrackGeometryV393", "WorldCarPoseV393",
    "DuelGeometryFrameV393", "DuelGeometryAuditV393",
    "audit_track_frame_duel_v393",
]
