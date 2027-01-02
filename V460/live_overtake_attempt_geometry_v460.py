"""V460 — event-only bridge from live runtime snapshots to duel geometry.

The caller invokes this adapter only after the race runtime emits a potential
overtake attempt. It consumes captured V158 snapshots; it never creates motion,
infers positions from lap-time gaps, or scans the race continuously.
"""
from __future__ import annotations

from typing import Mapping, Sequence

from V158.f1_runtime_progress_recorder_v158 import RuntimeSnapshotV158
from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V393.track_frame_duel_geometry_v393 import TrackGeometryV393, DuelGeometryAuditV393
from V450.vehicle_wheel_geometry_manifest_v450 import VehicleWheelGeometryEvidenceV450
from V452.wheel_manifest_duel_bridge_v452 import audit_duel_with_wheel_manifest_v452


def audit_overtake_attempt_v460(
    snapshots: Sequence[RuntimeSnapshotV158],
    *,
    attacker_id: str,
    defender_id: str,
    track: TrackGeometryV393,
    vehicle_length_m_by_car: Mapping[str, float],
    vehicle_width_m_by_car: Mapping[str, float],
    roster_ids: Sequence[str],
    wheel_geometry_records: Sequence[VehicleWheelGeometryEvidenceV450],
) -> DuelGeometryAuditV393:
    """Audit exactly one triggered pair using its captured synchronized motion.

    The input is a short time window around the attempt, not a continuous
    background feed. Every supplied snapshot must contain the full 18-car grid
    so V393 can verify synchronized timestamps; only the selected pair is
    geometrically evaluated.
    """
    if not snapshots:
        raise ValueError("V460 requires captured runtime snapshots for the attempt")
    if not attacker_id or not defender_id or attacker_id == defender_id:
        raise ValueError("V460 requires two distinct attempt participants")
    ids = tuple(roster_ids)
    if len(ids) != 18 or len(set(ids)) != 18:
        raise ValueError("V460 requires the validated 18-car roster")
    if set(vehicle_length_m_by_car) != set(ids) or set(vehicle_width_m_by_car) != set(ids):
        raise ValueError("V460 requires existing length and width data for all 18 cars")
    if {attacker_id, defender_id} - set(ids):
        raise ValueError("V460 attempt references a car outside the race roster")

    ordered = tuple(snapshots)
    timestamps = tuple(float(snapshot.timestamp_s) for snapshot in ordered)
    if any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("V460 attempt snapshots must have strictly increasing timestamps")

    samples = {car_id: [] for car_id in ids}
    previous: dict[str, tuple[int, float]] = {}
    for snapshot in ordered:
        rows = {row.car_id: row for row in snapshot.cars}
        if len(rows) != 18 or set(rows) != set(ids):
            raise ValueError("Each V460 snapshot must contain exactly the 18 roster cars")
        for car_id in ids:
            row = rows[car_id]
            if row.lateral_offset_m is None:
                raise ValueError(f"V460 lateral position is missing for {car_id}")
            prior = previous.get(car_id)
            if prior is not None:
                prior_lap, prior_distance = prior
                if row.lap < prior_lap or row.lap > prior_lap + 1:
                    raise ValueError("V460 per-car lap sequence cannot skip or reverse")
                if row.lap == prior_lap and row.distance_m <= prior_distance:
                    raise ValueError("V460 distance must increase within a lap")
                if row.lap == prior_lap + 1 and row.distance_m >= prior_distance:
                    raise ValueError("V460 distance must reset at a lap transition")
            previous[car_id] = (row.lap, row.distance_m)
            samples[car_id].append(LateralMotionSampleV377(
                float(snapshot.timestamp_s), float(row.distance_m),
                float(row.speed_kmh), float(row.lateral_offset_m),
            ))

    run = LateralMotionRunV377(
        float(track.circuit_length_m),
        {car_id: tuple(rows) for car_id, rows in samples.items()},
        "SIMULATION_GENERATED_WITH_EXPLICIT_LATERAL_TARGETS",
    )
    return audit_duel_with_wheel_manifest_v452(
        run, track, attacker_id=attacker_id, defender_id=defender_id,
        vehicle_length_m_by_car=dict(vehicle_length_m_by_car),
        vehicle_width_m_by_car=dict(vehicle_width_m_by_car),
        roster_ids=ids, wheel_geometry_records=wheel_geometry_records,
    )


__all__ = ["audit_overtake_attempt_v460"]
