"""Read-only readiness audit for the F1 motion engine inputs.

This module inventories existing source contracts. It does not create, estimate,
or calibrate vehicle or circuit physics values.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def _load(root: Path, relative_path: str) -> dict[str, Any]:
    with (root / relative_path).open(encoding="utf-8") as handle:
        return json.load(handle)


def build_readiness_audit(root: Path | None = None) -> dict[str, Any]:
    """Build a reproducible readiness report from versioned repository evidence."""
    root = root or Path(__file__).resolve().parents[1]
    force = _load(root, "V169/source_audit_manifest_v169.json")
    roster = _load(root, "V170/game_roster_18_target_v170.json")
    driver_circuit = _load(root, "V171/source_contract_v171.json")
    geometry = _load(root, "V174/six_feature_geometry_manifest_v174.json")
    centerlines = _load(root, "V141/tumftm_track_centerlines_v141.json")

    drivers = [
        driver
        for team in roster["teams"]
        for driver in team["drivers"]
    ]
    circuits = driver_circuit["circuits"]
    geometry_circuits = geometry["circuits"]
    telemetry_counts = driver_circuit["telemetry_counts"]
    missing_force_inputs = list(force["missing_force_inputs"])

    return {
        "version": "V222",
        "scope": "read-only physical-input readiness audit",
        "game_roster": {
            "team_count": len(roster["teams"]),
            "driver_count": len(drivers),
            "expected_driver_count": roster["target_driver_count"],
            "six_direct_driver_scores_available": geometry["target_roster"][
                "six_game_driver_scores_available"
            ],
            "driver_score_status": "MISSING_VALIDATED_SOURCE",
        },
        "circuits": {
            "championship_count": len(circuits),
            "geometry_candidate_count": len(geometry_circuits),
            "measured_centerline_count": centerlines["track_count"],
            "continuous_telemetry_count": telemetry_counts["continuous"],
            "aggregate_only_telemetry_count": telemetry_counts["aggregate_only"],
            "no_telemetry_count": telemetry_counts["no_telemetry"],
            "race_sim_ready_count": sum(
                1 for circuit in circuits if circuit["race_sim_ready"]
            ),
            "geometry_status": "CANDIDATE_NOT_VALIDATED",
        },
        "vehicle_dynamics": {
            "missing_force_input_count": len(missing_force_inputs),
            "missing_force_inputs": missing_force_inputs,
            "v40_v41_force_coupling": force["decision"],
            "status": "NOT_READY_FOR_EMPIRICAL_FORCE_COUPLING",
        },
        "motion_engine": {
            "requires_per_car_acceleration_braking_and_speed_limits": True,
            "requires_circuit_speed_profile": True,
            "validated_complete_18_circuit_speed_profiles": False,
            "status": "PARAMETERIZED_SOLVER_ONLY",
        },
        "safe_next_step": (
            "Acquire or locate validated source data for missing physical inputs; "
            "keep modelled geometry and test fixtures separate from empirical data."
        ),
        "governance": [
            "No inferred or fabricated vehicle/circuit values.",
            "No changes to frozen rules, coefficients, weights, tyre models, or race classification.",
            "No replacement of historical versions.",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(build_readiness_audit(), indent=2, ensure_ascii=False))
