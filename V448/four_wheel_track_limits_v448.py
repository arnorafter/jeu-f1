"""V448 — explicit four-wheel track-limit audit for two-car duel frames.

The audit locates each wheel centre from the vehicle pose, wheelbase and
axle track width. It counts wheel centres outside the supplied left/right
track boundaries at each observed timestamp. One wheel outside is tolerated;
two or more are a violation. This is a sampled rule audit, not a continuous
tyre-contact-patch or between-sample boundary proof.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping

from V377.lateral_motion_v377 import LateralMotionRunV377
from V393.track_frame_duel_geometry_v393 import (
    DuelGeometryAuditV393, TrackGeometryV393, _track_widths_at_v393,
    _tangent_at_v393,
)


@dataclass(frozen=True)
class WheelPositionV448:
    wheel_id: str
    x_m: float
    y_m: float
    track_station_m: float
    lateral_offset_m: float
    within_track: bool


@dataclass(frozen=True)
class CarWheelFrameV448:
    timestamp_s: float
    car_id: str
    wheels: tuple[WheelPositionV448, ...]
    outside_wheel_count: int
    rule_violation: bool


@dataclass(frozen=True)
class FourWheelTrackAuditV448:
    attacker_id: str
    defender_id: str
    frames: tuple[CarWheelFrameV448, ...]
    checked_car_frames: int
    violation_count: int
    sampled_rule_passed: bool
    provenance: str = "V448_EXPLICIT_WHEELBASE_AXLE_TRACK_WIDTH_AND_TRACK_EDGE_AUDIT"


def audit_four_wheel_track_limits_v448(
    run: LateralMotionRunV377,
    track: TrackGeometryV393,
    duel: DuelGeometryAuditV393,
    *,
    wheelbase_m_by_car: Mapping[str, float],
    axle_track_width_m_by_car: Mapping[str, float],
) -> FourWheelTrackAuditV448:
    """Count wheel centres beyond the local left/right track edge at each sample."""
    ids = set(run.samples_by_car)
    duel_ids = {duel.attacker_id, duel.defender_id}
    if set(wheelbase_m_by_car) != duel_ids or set(axle_track_width_m_by_car) != duel_ids:
        raise ValueError("V448 requires explicit wheelbase and axle track width for the two duel cars only")
    if duel.attacker_id == duel.defender_id or {duel.attacker_id, duel.defender_id} - ids:
        raise ValueError("V448 requires two distinct duel cars present in the motion run")
    if duel.checked_timestamps < 2:
        raise ValueError("V448 requires at least two synchronized duel timestamps")
    if abs(run.circuit_length_m - track.circuit_length_m) > 1e-6:
        raise ValueError("V448 track and motion circuit lengths must match")
    for cid in duel_ids:
        wb, tw = wheelbase_m_by_car[cid], axle_track_width_m_by_car[cid]
        if not isfinite(wb) or not isfinite(tw) or wb <= 0 or tw <= 0:
            raise ValueError("V448 wheelbase and axle track width must be finite and positive")
    if any(p.width_right_m is None or p.width_left_m is None for p in track.points):
        raise ValueError("V448 cannot count wheels outside when track widths are unknown")

    rows = []
    for cid in (duel.attacker_id, duel.defender_id):
        car_poses = duel.world_poses_by_car[cid]
        motion_rows = run.samples_by_car[cid]
        if len(car_poses) != len(motion_rows):
            raise ValueError("V448 duel poses and motion samples must align")
        half_wheelbase = wheelbase_m_by_car[cid] / 2.0
        half_track = axle_track_width_m_by_car[cid] / 2.0
        for pose, motion in zip(car_poses, motion_rows):
            if abs(pose.timestamp_s - motion.timestamp_s) > 1e-9:
                raise ValueError("V448 duel poses and motion timestamps must align")
            tx, ty = _tangent_at_v393(track, motion.distance_m)
            right_axis = (ty, -tx)
            forward = (pose.heading_x, pose.heading_y)
            vehicle_left = (-pose.heading_y, pose.heading_x)
            wheels = []
            for axle, longitudinal in (("front", half_wheelbase), ("rear", -half_wheelbase)):
                for side, lateral in (("left", half_track), ("right", -half_track)):
                    x = pose.x_m + longitudinal * forward[0] + lateral * vehicle_left[0]
                    y = pose.y_m + longitudinal * forward[1] + lateral * vehicle_left[1]
                    dx, dy = x - pose.x_m, y - pose.y_m
                    station_delta = dx * tx + dy * ty
                    wheel_station = (motion.distance_m + station_delta) % track.circuit_length_m
                    wheel_lateral = motion.lateral_offset_m + dx * right_axis[0] + dy * right_axis[1]
                    widths = _track_widths_at_v393(track, wheel_station)
                    if widths is None:
                        raise ValueError("V448 track widths are unknown at a wheel station")
                    right_width, left_width = widths
                    within = -left_width <= wheel_lateral <= right_width
                    wheels.append(WheelPositionV448(
                        f"{axle}_{side}", x, y, wheel_station, wheel_lateral, within
                    ))
            outside = sum(not wheel.within_track for wheel in wheels)
            rows.append(CarWheelFrameV448(
                pose.timestamp_s, cid, tuple(wheels), outside, outside >= 2
            ))
    violations = sum(row.rule_violation for row in rows)
    return FourWheelTrackAuditV448(
        duel.attacker_id, duel.defender_id, tuple(rows), len(rows),
        violations, violations == 0,
    )


__all__ = [
    "WheelPositionV448", "CarWheelFrameV448", "FourWheelTrackAuditV448",
    "audit_four_wheel_track_limits_v448",
]
