"""V453 — fail-closed source-evidence bridge into the V395 duel pipeline.

The repository does not bundle production wheel dimensions. Callers must
supply the complete source-backed 18-car manifest; no default dimensions or
synthetic values are created here. Synthetic records are test fixtures only.
"""
from __future__ import annotations

from typing import Mapping, Sequence

from V377.lateral_motion_v377 import LateralMotionRunV377
from V394.track_geometry_loader_v394 import LoadedTrackGeometryV394
from V446.three_circuit_duel_corridor_v446 import DuelCircuitCorridorV446
from V450.vehicle_wheel_geometry_manifest_v450 import VehicleWheelGeometryEvidenceV450
from V454.standard_2024_gameplay_geometry_v454 import build_standard_2024_gameplay_wheel_records_v454
from V451.strict_wheel_geometry_payload_v451 import validate_wheel_geometry_payload_v451
from V395.track_aware_overtake_v395 import TrackAwareOvertakeRunV395, run_track_aware_overtake_v395


def run_production_manifest_overtake_v453(
    source_run: LateralMotionRunV377,
    *,
    roster_ids: Sequence[str],
    wheel_geometry_records: Sequence[VehicleWheelGeometryEvidenceV450] | None = None,
    circuit_name: str,
    scenario_id: str,
    attacker_id: str,
    defender_id: str,
    max_lateral_speed_mps_by_car: Mapping[str, float],
    max_lateral_accel_mps2_by_car: Mapping[str, float],
    vehicle_length_m_by_car: Mapping[str, float],
    vehicle_width_m_by_car: Mapping[str, float],
    envelope_radius_m: float,
    initial_attacker_deficit_m: float,
    maximum_side_by_side_gap_m: float,
    required_exit_lead_m: float,
    allow_unvalidated_geometry: bool = False,
    gameplay_corridor: DuelCircuitCorridorV446 | None = None,
) -> TrackAwareOvertakeRunV395:
    """Validate all 18 wheel records before forwarding the duel to V395.

    The manifest roster must match the simulation's car IDs exactly. If no records
    are supplied, V454 applies the same simple 2024-style gameplay geometry to
    all 18 cars. V395 receives validated wheelbase and axle-track maps.
    """
    if isinstance(roster_ids, (str, bytes)) or not isinstance(roster_ids, Sequence):
        raise ValueError("V453 roster_ids must be a sequence of 18 car IDs")
    if set(roster_ids) != set(source_run.samples_by_car):
        raise ValueError("V453 manifest roster must match the simulation roster exactly")
    records = (wheel_geometry_records if wheel_geometry_records is not None
               else build_standard_2024_gameplay_wheel_records_v454(roster_ids))
    manifest = validate_wheel_geometry_payload_v451(roster_ids, records)
    return run_track_aware_overtake_v395(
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
        gameplay_corridor=gameplay_corridor,
    )


__all__ = ["run_production_manifest_overtake_v453"]
