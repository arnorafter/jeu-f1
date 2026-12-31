"""V385 — end-to-end execution and diagnostics for the V384 overtake scenarios.

This runner composes the existing V384 -> V381 -> V380 -> V383 pipeline.
All dynamics and acceptance thresholds remain explicit caller inputs; V385
adds orchestration and comparable diagnostics only.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping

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
    OvertakeScenarioDefinitionV384, build_overtake_scenario_plan_v384,
    get_overtake_scenario_v384,
)


@dataclass(frozen=True)
class OvertakeScenarioRunV385:
    scenario: OvertakeScenarioDefinitionV384
    target_run: OvertakeTargetRunV381
    tracked_run: ContinuousLateralRunV380
    audit: IntegratedOvertakeAuditV383
    attacker_return_error_m: float
    defender_return_error_m: float
    expected_outcome_matches: bool
    accepted: bool
    provenance: str = "V384_V381_V380_V383_END_TO_END_SCENARIO_RUN"


def run_overtake_scenario_v385(
    source_run: LateralMotionRunV377,
    *,
    scenario_id: str,
    attacker_id: str,
    defender_id: str,
    max_lateral_speed_mps_by_car: Mapping[str, float],
    max_lateral_accel_mps2_by_car: Mapping[str, float],
    envelope_radius_m: float,
    initial_attacker_deficit_m: float,
    maximum_side_by_side_gap_m: float,
    required_exit_lead_m: float,
) -> OvertakeScenarioRunV385:
    """Execute one authored scenario through planning, tracking and audit.

    The caller owns every physical limit and longitudinal acceptance value.
    The scenario's expected_longitudinal_pass field is used only as a QA
    expectation comparison; it never changes the measured result.
    """
    if not isfinite(envelope_radius_m) or envelope_radius_m <= 0:
        raise ValueError("V385 envelope radius must be finite and positive")
    scenario = get_overtake_scenario_v384(scenario_id)
    plan = build_overtake_scenario_plan_v384(
        source_run, scenario_id=scenario_id,
        attacker_id=attacker_id, defender_id=defender_id,
    )
    target_run = build_overtake_target_run_v381(source_run, plan)
    tracked = track_lateral_solution_v380(
        source_run, target_run.run,
        max_lateral_speed_mps_by_car=max_lateral_speed_mps_by_car,
        max_lateral_accel_mps2_by_car=max_lateral_accel_mps2_by_car,
    )
    audit = audit_complete_overtake_v383(
        tracked, target_run,
        envelope_radius_m=envelope_radius_m,
        initial_attacker_deficit_m=initial_attacker_deficit_m,
        maximum_side_by_side_gap_m=maximum_side_by_side_gap_m,
        required_exit_lead_m=required_exit_lead_m,
    )

    attacker_rows = tracked.run.samples_by_car[attacker_id]
    defender_rows = tracked.run.samples_by_car[defender_id]
    attacker_return_error = abs(attacker_rows[-1].lateral_offset_m - attacker_rows[0].lateral_offset_m)
    defender_return_error = abs(defender_rows[-1].lateral_offset_m - defender_rows[0].lateral_offset_m)
    expected_matches = audit.longitudinal.passed == scenario.expected_longitudinal_pass
    return OvertakeScenarioRunV385(
        scenario, target_run, tracked, audit,
        attacker_return_error, defender_return_error,
        expected_matches, audit.accepted,
    )


__all__ = ["OvertakeScenarioRunV385", "run_overtake_scenario_v385"]
