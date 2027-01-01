"""V445 — continuous fail-closed gate for a track-aware two-car overtake.

V445 composes the existing V395 scenario/track-frame pipeline with the
already validated V413 sampled-plus-swept acceptance gate. It adds no
sporting rule, geometry, width, vehicle parameter, or fault assignment.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from V393.track_frame_duel_geometry_v393 import DuelGeometryAuditV393
from V395.track_aware_overtake_v395 import (
    TrackAwareOvertakeRunV395, run_track_aware_overtake_v395,
)
from V413.continuous_duel_acceptance_v413 import (
    ContinuousDuelAcceptanceV413, audit_continuous_duel_acceptance_v413,
)
from V377.lateral_motion_v377 import LateralMotionRunV377


@dataclass(frozen=True)
class ContinuousTrackAwareDuelV445:
    track_aware_run: TrackAwareOvertakeRunV395
    continuous_gate: ContinuousDuelAcceptanceV413
    accepted: bool
    provenance: str = "V445_V395_TRACK_GEOMETRY_PLUS_V413_CONTINUOUS_SWEPT_GATE"


def run_continuous_track_aware_duel_v445(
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
    envelope_radius_m: float,
    initial_attacker_deficit_m: float,
    maximum_side_by_side_gap_m: float,
    required_exit_lead_m: float,
    max_subdivisions: int = 4096,
    allow_unvalidated_geometry: bool = False,
) -> ContinuousTrackAwareDuelV445:
    """Accept only a sampled-clear V395 duel with every swept interval certified."""
    base = run_track_aware_overtake_v395(
        source_run,
        circuit_name=circuit_name,
        scenario_id=scenario_id,
        attacker_id=attacker_id,
        defender_id=defender_id,
        max_lateral_speed_mps_by_car=max_lateral_speed_mps_by_car,
        max_lateral_accel_mps2_by_car=max_lateral_accel_mps2_by_car,
        vehicle_length_m_by_car=vehicle_length_m_by_car,
        vehicle_width_m_by_car=vehicle_width_m_by_car,
        envelope_radius_m=envelope_radius_m,
        initial_attacker_deficit_m=initial_attacker_deficit_m,
        maximum_side_by_side_gap_m=maximum_side_by_side_gap_m,
        required_exit_lead_m=required_exit_lead_m,
        allow_unvalidated_geometry=allow_unvalidated_geometry,
    )
    gate = audit_continuous_duel_acceptance_v413(
        base.geometry_audit,
        vehicle_length_m_by_car=dict(vehicle_length_m_by_car),
        vehicle_width_m_by_car=dict(vehicle_width_m_by_car),
        sampled_candidate_accepted=base.scenario_run.accepted,
        max_subdivisions=max_subdivisions,
    )
    accepted = bool(base.candidate_accepted and gate.accepted)
    return ContinuousTrackAwareDuelV445(base, gate, accepted)


__all__ = ["ContinuousTrackAwareDuelV445", "run_continuous_track_aware_duel_v445"]
