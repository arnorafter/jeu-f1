"""V452 — connect the validated 18-car wheel manifest to V393 duel geometry.

This adapter is additive: V393, V450 and V451 remain unchanged. Production
wheel dimensions must arrive as source-backed records; synthetic records are
used only by the unit tests.
"""
from __future__ import annotations

from typing import Sequence

from V377.lateral_motion_v377 import LateralMotionRunV377
from V393.track_frame_duel_geometry_v393 import (
    DuelGeometryAuditV393,
    TrackGeometryV393,
    audit_track_frame_duel_v393,
)
from V450.vehicle_wheel_geometry_manifest_v450 import (
    VehicleWheelGeometryEvidenceV450,
)
from V451.strict_wheel_geometry_payload_v451 import (
    validate_wheel_geometry_payload_v451,
)


def audit_duel_with_wheel_manifest_v452(
    run: LateralMotionRunV377,
    track: TrackGeometryV393,
    *,
    attacker_id: str,
    defender_id: str,
    vehicle_length_m_by_car: dict[str, float],
    vehicle_width_m_by_car: dict[str, float],
    roster_ids: Sequence[str],
    wheel_geometry_records: Sequence[VehicleWheelGeometryEvidenceV450],
) -> DuelGeometryAuditV393:
    """Validate all 18 wheel records and pass their dimensions into V393.

    The roster must match the simulation exactly. No fallback dimensions or
    body-size substitutions are allowed. V393 retains the existing rule that
    one wheel outside is tolerated and two or more are not.
    """
    if (
        isinstance(roster_ids, (str, bytes))
        or not isinstance(roster_ids, Sequence)
        or any(not isinstance(car_id, str) or not car_id.strip() for car_id in roster_ids)
    ):
        raise ValueError("V452 roster must be a sequence of non-empty car IDs")
    if set(roster_ids) != set(run.samples_by_car):
        raise ValueError(
            "V452 manifest roster must match the 18 cars in the simulation"
        )
    manifest = validate_wheel_geometry_payload_v451(
        roster_ids, wheel_geometry_records
    )
    return audit_track_frame_duel_v393(
        run,
        track,
        attacker_id=attacker_id,
        defender_id=defender_id,
        vehicle_length_m_by_car=vehicle_length_m_by_car,
        vehicle_width_m_by_car=vehicle_width_m_by_car,
        wheelbase_m_by_car=manifest.wheelbase_m_by_car,
        wheel_track_m_by_car=manifest.wheel_track_m_by_car,
    )


__all__ = ["audit_duel_with_wheel_manifest_v452"]
