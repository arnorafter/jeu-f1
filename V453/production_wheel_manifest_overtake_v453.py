"""V453 — source-backed wheel manifest integration for the V395 race pipeline.

V395 remains unchanged. V453 validates the complete 18-car manifest, passes
wheelbase/track values into V395, then independently checks that V452 produces
the identical V393 geometry audit on the exact tracked scenario run.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

from V377.lateral_motion_v377 import LateralMotionRunV377
from V393.track_frame_duel_geometry_v393 import DuelGeometryAuditV393
from V395.track_aware_overtake_v395 import (
    TrackAwareOvertakeRunV395,
    run_track_aware_overtake_v395,
)
from V450.vehicle_wheel_geometry_manifest_v450 import (
    VehicleWheelGeometryEvidenceV450,
)
from V451.strict_wheel_geometry_payload_v451 import (
    validate_wheel_geometry_payload_v451,
)
from V452.wheel_manifest_duel_bridge_v452 import (
    audit_duel_with_wheel_manifest_v452,
)


@dataclass(frozen=True)
class ManifestIntegratedOvertakeRunV453:
    pipeline_run: TrackAwareOvertakeRunV395
    manifest_geometry_audit: DuelGeometryAuditV393
    provenance: str = "V453_V451_V395_V452_SOURCE_BACKED_WHEEL_MANIFEST_PIPELINE"

    @property
    def candidate_accepted(self) -> bool:
        return self.pipeline_run.candidate_accepted


def run_manifest_integrated_overtake_v453(
    source_run: LateralMotionRunV377,
    *,
    circuit_name: str,
    scenario_id: str,
    attacker_id: str,
    defender_id: str,
    max_lateral_speed_mps_by_car: Mapping[str, float],
    max_lateral_accel_mps2_by_car: Mapping[str, float],
    vehicle_length_m_by_car: Mapping[str, float],
    vehicle_width_m_by_car: Mapping[str, float],
    roster_ids: Sequence[str],
    wheel_geometry_records: Sequence[VehicleWheelGeometryEvidenceV450],
    envelope_radius_m: float,
    initial_attacker_deficit_m: float,
    maximum_side_by_side_gap_m: float,
    required_exit_lead_m: float,
    allow_unvalidated_geometry: bool = False,
) -> ManifestIntegratedOvertakeRunV453:
    """Run V395 only after strict 18-car wheel evidence validation.

    No wheel dimensions are inferred or defaulted. The V452 audit is then
    applied to the exact V385 tracked run produced by V395; disagreement
    between the two geometry paths is treated as an integration error.
    """
    if (
        isinstance(roster_ids, (str, bytes))
        or not isinstance(roster_ids, Sequence)
        or len(roster_ids) != 18
        or any(not isinstance(car_id, str) or not car_id.strip() for car_id in roster_ids)
    ):
        raise ValueError("V453 manifest roster must contain exactly 18 non-empty car IDs")
    if len(set(roster_ids)) != 18 or set(roster_ids) != set(source_run.samples_by_car):
        raise ValueError("V453 manifest roster must match the 18 cars in the simulation")
    manifest = validate_wheel_geometry_payload_v451(
        roster_ids, wheel_geometry_records
    )
    pipeline = run_track_aware_overtake_v395(
        source_run,
        circuit_name=circuit_name,
        scenario_id=scenario_id,
        attacker_id=attacker_id,
        defender_id=defender_id,
        max_lateral_speed_mps_by_car=max_lateral_speed_mps_by_car,
        max_lateral_accel_mps2_by_car=max_lateral_accel_mps2_by_car,
        vehicle_length_m_by_car=vehicle_length_m_by_car,
        vehicle_width_m_by_car=vehicle_width_m_by_car,
        wheelbase_m_by_car=manifest.wheelbase_m_by_car,
        wheel_track_m_by_car=manifest.wheel_track_m_by_car,
        envelope_radius_m=envelope_radius_m,
        initial_attacker_deficit_m=initial_attacker_deficit_m,
        maximum_side_by_side_gap_m=maximum_side_by_side_gap_m,
        required_exit_lead_m=required_exit_lead_m,
        allow_unvalidated_geometry=allow_unvalidated_geometry,
    )
    manifest_audit = audit_duel_with_wheel_manifest_v452(
        pipeline.scenario_run.tracked_run.run,
        pipeline.circuit.geometry,
        attacker_id=attacker_id,
        defender_id=defender_id,
        vehicle_length_m_by_car=dict(vehicle_length_m_by_car),
        vehicle_width_m_by_car=dict(vehicle_width_m_by_car),
        roster_ids=roster_ids,
        wheel_geometry_records=wheel_geometry_records,
    )
    if manifest_audit != pipeline.geometry_audit:
        raise RuntimeError(
            "V453 V452 manifest audit disagrees with the V395 geometry audit"
        )
    return ManifestIntegratedOvertakeRunV453(pipeline, manifest_audit)


__all__ = [
    "ManifestIntegratedOvertakeRunV453",
    "run_manifest_integrated_overtake_v453",
]
