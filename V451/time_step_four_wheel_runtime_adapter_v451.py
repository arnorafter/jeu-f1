"""V451 — audit four-wheel track limits from synchronized V161 motion.

This adapter consumes an existing time-step motion run plus explicit V377
lateral targets, circuit centreline/edge widths, and per-car dimensions.
It never infers lateral targets, vehicle dimensions, or track widths. The
result is a sampled audit; it is not a continuous proof between timestamps.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

from V161.f1_time_step_motion_engine_v161 import MotionRunV161
from V377.lateral_motion_v377 import LateralTargetV377, evolve_lateral_motion_v377
from V393.track_frame_duel_geometry_v393 import (
    TrackGeometryV393, audit_track_frame_duel_v393,
)
from V448.four_wheel_track_limits_v448 import (
    FourWheelTrackAuditV448, audit_four_wheel_track_limits_v448,
)


@dataclass(frozen=True)
class RuntimeWheelAuditV451:
    circuit_length_m: float
    attacker_id: str
    defender_id: str
    status: str
    accepted: bool
    wheel_audit: FourWheelTrackAuditV448 | None
    checked_timestamps: int
    provenance: str = "V451_V161_TIME_STEP_PLUS_EXPLICIT_V377_LATERAL_AND_V393_TRACK_GEOMETRY"


def audit_time_step_four_wheel_limits_v451(
    motion_run: MotionRunV161,
    track: TrackGeometryV393,
    targets_by_car: Mapping[str, Sequence[LateralTargetV377]],
    max_lateral_speed_mps_by_car: Mapping[str, float],
    *,
    attacker_id: str,
    defender_id: str,
    vehicle_length_m_by_car: Mapping[str, float],
    vehicle_width_m_by_car: Mapping[str, float],
    wheelbase_m_by_car: Mapping[str, float],
    axle_track_width_m_by_car: Mapping[str, float],
) -> RuntimeWheelAuditV451:
    """Apply the two-wheels-out rule to synchronized time-step motion samples."""
    if motion_run.provenance != "SIMULATION_GENERATED":
        raise ValueError("V451 requires explicit V161 simulation provenance")
    if len(motion_run.frames) < 2:
        raise ValueError("V451 requires at least two synchronized motion frames")
    ids = set(motion_run.frames[0].vehicles)
    if len(ids) != 18 or attacker_id == defender_id or {attacker_id, defender_id} - ids:
        raise ValueError("V451 requires 18 cars and two distinct duel participants")
    if set(targets_by_car) != ids or set(max_lateral_speed_mps_by_car) != ids:
        raise ValueError("V451 requires explicit lateral targets and speed limits for all 18 cars")
    if abs(motion_run.circuit_length_m - track.circuit_length_m) > 1e-6:
        raise ValueError("V451 motion and track lengths must match")

    width_presence = tuple(
        p.width_right_m is not None and p.width_left_m is not None
        for p in track.points
    )
    if not any(width_presence):
        return RuntimeWheelAuditV451(
            track.circuit_length_m, attacker_id, defender_id,
            "NOT_ASSESSABLE_TRACK_WIDTHS_UNKNOWN", False, None, 0,
        )
    if not all(width_presence):
        raise ValueError("V451 track widths must be supplied at every centreline point")

    lateral_run = evolve_lateral_motion_v377(
        motion_run, targets_by_car, max_lateral_speed_mps_by_car,
    )
    geometry = audit_track_frame_duel_v393(
        lateral_run, track,
        attacker_id=attacker_id, defender_id=defender_id,
        vehicle_length_m_by_car=vehicle_length_m_by_car,
        vehicle_width_m_by_car=vehicle_width_m_by_car,
    )
    duel_ids = {attacker_id, defender_id}
    if set(wheelbase_m_by_car) != duel_ids or set(axle_track_width_m_by_car) != duel_ids:
        raise ValueError("V451 requires explicit wheelbase and axle track width for both duel cars")
    wheel_audit = audit_four_wheel_track_limits_v448(
        lateral_run, track, geometry,
        wheelbase_m_by_car=wheelbase_m_by_car,
        axle_track_width_m_by_car=axle_track_width_m_by_car,
    )
    status = "PASS" if wheel_audit.sampled_rule_passed else "FAIL_TWO_OR_MORE_WHEELS_OUT"
    return RuntimeWheelAuditV451(
        track.circuit_length_m, attacker_id, defender_id, status,
        wheel_audit.sampled_rule_passed, wheel_audit, geometry.checked_timestamps,
    )


__all__ = ["RuntimeWheelAuditV451", "audit_time_step_four_wheel_limits_v451"]
