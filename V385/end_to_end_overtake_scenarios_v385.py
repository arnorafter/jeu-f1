"""V385 — end-to-end execution and measurement of V384 overtake scenarios.

Runs the authored V384 lateral profile through V381, V380 and V383. All
longitudinal inputs and dynamics/envelope criteria are caller-supplied; this
module adds no sporting or vehicle constants.
"""
from __future__ import annotations

from dataclasses import dataclass

from V377.lateral_motion_v377 import LateralMotionRunV377
from V380.continuous_lateral_motion_v380 import (
    ContinuousLateralRunV380, track_lateral_solution_v380,
)
from V381.overtake_phase_coordinator_v381 import (
    OvertakeTargetRunV381, build_overtake_target_run_v381,
)
from V383.simple_envelope_overtake_audit_v383 import (
    IntegratedOvertakeAuditV383, audit_complete_overtake_v383,
)
from V384.overtake_scenario_library_v384 import (
    OvertakeScenarioDefinitionV384, get_overtake_scenario_v384,
    build_overtake_scenario_plan_v384,
)


@dataclass(frozen=True)
class OvertakeScenarioResultV385:
    scenario: OvertakeScenarioDefinitionV384
    target: OvertakeTargetRunV381
    tracked: ContinuousLateralRunV380
    audit: IntegratedOvertakeAuditV383
    attacker_return_error_m: float
    defender_return_error_m: float
    accepted: bool
    provenance: str = "V384_TO_V381_TO_V380_TO_V383_END_TO_END"


def run_overtake_scenario_v385(
    source_run: LateralMotionRunV377,
    *,
    scenario_id: str,
    attacker_id: str,
    defender_id: str,
    max_lateral_speed_mps_by_car: dict[str, float],
    max_lateral_accel_mps2_by_car: dict[str, float],
    envelope_radius_m: float,
    initial_attacker_deficit_m: float,
    maximum_side_by_side_gap_m: float,
    required_exit_lead_m: float,
) -> OvertakeScenarioResultV385:
    """Execute one scenario and return measured trajectory and audit evidence."""
    scenario = get_overtake_scenario_v384(scenario_id)
    plan = build_overtake_scenario_plan_v384(
        source_run, scenario_id=scenario_id,
        attacker_id=attacker_id, defender_id=defender_id,
    )
    target = build_overtake_target_run_v381(source_run, plan)
    tracked = track_lateral_solution_v380(
        source_run, target.run,
        max_lateral_speed_mps_by_car=max_lateral_speed_mps_by_car,
        max_lateral_accel_mps2_by_car=max_lateral_accel_mps2_by_car,
    )
    audit = audit_complete_overtake_v383(
        tracked, target,
        envelope_radius_m=envelope_radius_m,
        initial_attacker_deficit_m=initial_attacker_deficit_m,
        maximum_side_by_side_gap_m=maximum_side_by_side_gap_m,
        required_exit_lead_m=required_exit_lead_m,
    )
    attacker_rows = tracked.run.samples_by_car[attacker_id]
    defender_rows = tracked.run.samples_by_car[defender_id]
    attacker_return_error = abs(attacker_rows[-1].lateral_offset_m - attacker_rows[0].lateral_offset_m)
    defender_return_error = abs(defender_rows[-1].lateral_offset_m - defender_rows[0].lateral_offset_m)
    return OvertakeScenarioResultV385(
        scenario, target, tracked, audit, attacker_return_error,
        defender_return_error, audit.accepted,
    )


__all__ = ["OvertakeScenarioResultV385", "run_overtake_scenario_v385"]
