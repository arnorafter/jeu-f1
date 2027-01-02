"""V395 — connect authored two-car overtake scenarios to real track geometry.

This wrapper composes V385 scenario execution, V394's fail-closed circuit
geometry loader, V393's world-plane oriented-rectangle duel audit, and V404's
continuous swept-rectangle clearance proof. Track-edge checks are sampled only;
they are not a continuous boundary-clearance proof. No sporting responsibility
or penalty decisions are made.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from V377.lateral_motion_v377 import LateralMotionRunV377
from V385.overtake_scenario_runner_v385 import (
    OvertakeScenarioRunV385, run_overtake_scenario_v385,
)
from V393.track_frame_duel_geometry_v393 import (
    DuelGeometryAuditV393, audit_track_frame_duel_v393,
)
from V404.swept_rectangles_v404 import (
    SweptRectAuditV404, audit_swept_rectangles_v404,
)
from V394.track_geometry_loader_v394 import (
    LoadedTrackGeometryV394, load_track_geometry_v394,
)
from V446.three_circuit_duel_corridor_v446 import (
    DuelCircuitCorridorV446, load_duel_circuit_corridor_v446,
)


@dataclass(frozen=True)
class TrackAwareOvertakeRunV395:
    circuit: LoadedTrackGeometryV394
    scenario_run: OvertakeScenarioRunV385
    geometry_audit: DuelGeometryAuditV393
    swept_geometry_audit: SweptRectAuditV404
    track_limits_sampled_clear: bool | None
    contact_free: bool
    duel_resolved: bool

    @property
    def track_limits_clear(self) -> bool | None:
        """Backward-compatible alias; this result checks sampled poses only."""
        return self.track_limits_sampled_clear
    candidate_accepted: bool
    provenance: str = "V395_V385_V446_V393_TRACK_AWARE_OVERTAKE_PIPELINE"


def run_track_aware_overtake_v395(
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
    wheelbase_m_by_car: Mapping[str, float] | None = None,
    wheel_track_m_by_car: Mapping[str, float] | None = None,
    envelope_radius_m: float,
    initial_attacker_deficit_m: float,
    maximum_side_by_side_gap_m: float,
    required_exit_lead_m: float,
    allow_unvalidated_geometry: bool = False,
    gameplay_corridor: DuelCircuitCorridorV446 | None = None,
) -> TrackAwareOvertakeRunV395:
    """Run an authored duel using the unified three-circuit gameplay corridor.

    When gameplay_corridor is supplied, its per-station left/right widths are
    the in-game limits for this run; no FIA survey certification is implied.
    Legacy V394 loading remains available when omitted.
    """
    if gameplay_corridor is not None:
        corridor = gameplay_corridor
        if corridor.circuit_name != circuit_name:
            raise ValueError(
                f"V395 corridor {corridor.circuit_name} does not match {circuit_name}"
            )
    elif circuit_name in ("Abu Dhabi", "Imola", "Zandvoort"):
        # These three game corridors are locked gameplay rules. They load
        # without a research-only opt-in; FIA certification remains separate.
        corridor = load_duel_circuit_corridor_v446(circuit_name)
    else:
        corridor = None

    if corridor is not None:
        geometry_track = corridor.geometry
        circuit = LoadedTrackGeometryV394(
            circuit_name=circuit_name,
            geometry=geometry_track,
            width_right_m_by_point=tuple(
                point.width_right_m for point in geometry_track.points
            ),
            width_left_m_by_point=tuple(
                point.width_left_m for point in geometry_track.points
            ),
            quality_status=corridor.quality_status,
            quality_note=(
                f"Locked gameplay corridor from {corridor.source_version}; "
                "used as the game's fixed track-boundary approximation. "
                "Not represented as FIA surveyed/certified track limits."
            ),
            source_file=f"{corridor.source_version} gameplay corridor",
        )
    else:
        # Preserve the full-calendar legacy path for other circuits.
        circuit = load_track_geometry_v394(
            circuit_name, allow_unvalidated=allow_unvalidated_geometry
        )
        geometry_track = circuit.geometry
    if abs(source_run.circuit_length_m - geometry_track.circuit_length_m) > 25.0:
        raise ValueError(
            f"V395 source run length does not match {circuit_name} gameplay corridor"
        )
    scenario = run_overtake_scenario_v385(
        source_run,
        scenario_id=scenario_id,
        attacker_id=attacker_id,
        defender_id=defender_id,
        max_lateral_speed_mps_by_car=max_lateral_speed_mps_by_car,
        max_lateral_accel_mps2_by_car=max_lateral_accel_mps2_by_car,
        envelope_radius_m=envelope_radius_m,
        initial_attacker_deficit_m=initial_attacker_deficit_m,
        maximum_side_by_side_gap_m=maximum_side_by_side_gap_m,
        required_exit_lead_m=required_exit_lead_m,
    )
    geometry = audit_track_frame_duel_v393(
        scenario.tracked_run.run,
        geometry_track,
        attacker_id=attacker_id,
        defender_id=defender_id,
        vehicle_length_m_by_car=vehicle_length_m_by_car,
        vehicle_width_m_by_car=vehicle_width_m_by_car,
        wheelbase_m_by_car=wheelbase_m_by_car,
        wheel_track_m_by_car=wheel_track_m_by_car,
    )
    swept_geometry = audit_swept_rectangles_v404(
        geometry,
        vehicle_length_m_by_car=vehicle_length_m_by_car,
        vehicle_width_m_by_car=vehicle_width_m_by_car,
        max_subdivisions=4096,
    )
    # Fail closed: sampled poses alone cannot certify a two-car duel.
    # Every interval must have a positive continuous-time clearance proof.
    edge_checks = tuple(
        value
        for frame in geometry.frames
        for value in (frame.attacker_wheels_outside_track, frame.defender_wheels_outside_track)
    )
    # This is deliberately named as a sampled check: it does not certify
    # the continuous path between timestamps. None means no verified widths.
    track_limits_sampled_clear = (
        None if any(value is None for value in edge_checks)
        else all(value < 2 for value in edge_checks)
    )
    # Vehicle-to-vehicle contact and track-boundary legality are separate
    # outcomes. Unknown wheel geometry must not be mislabeled as a collision,
    # but it still blocks candidate acceptance below.
    contact_free = (
        geometry.overlap_count == 0
        and swept_geometry.unresolved_interval_count == 0
    )
    # Resolution and clean-pass acceptance are deliberately separate.
    # A contact or track departure is a possible duel outcome, not a reason
    # to suppress the duel. Only unresolved swept intervals prevent resolution.
    duel_resolved = (
        scenario.audit.longitudinal.passed
        and all(
            interval.certified_clear or interval.midpoint_overlap_detected
            for interval in swept_geometry.intervals
        )
    )
    candidate_accepted = (
        duel_resolved and contact_free and track_limits_sampled_clear is True
    )
    return TrackAwareOvertakeRunV395(
        circuit, scenario, geometry, swept_geometry, track_limits_sampled_clear,
        contact_free, duel_resolved, candidate_accepted,
    )


__all__ = ["TrackAwareOvertakeRunV395", "run_track_aware_overtake_v395"]
