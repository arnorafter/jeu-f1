"""V224 — validated vehicle descriptors for downstream race simulation.

This adapter joins the official 18-driver roster to the frozen V120
engine/chassis reference. It deliberately does NOT derive physical acceleration,
braking or top-speed values from rating points or lap-time deltas.
"""
from __future__ import annotations

from typing import Any

from V114.f1_new_game_setup_v114 import (
    DRIVER_ATTRIBUTES,
    OFFICIAL_GPS,
    OFFICIAL_TEAMS,
    load_official_roster_v114,
)
from V120.f1_car_potential_generator_v120 import (
    build_car_potential_matrix_v120,
    load_car_potential_calibration_v120,
)

MISSING_PHYSICAL_INPUTS = (
    "max_accel_mps2",
    "max_brake_mps2",
    "max_speed_kmh",
)
PROVENANCE = "OFFICIAL_V114_ROSTER_AND_FROZEN_V120_STATIC_REFERENCE"


def build_vehicle_input_contract_v224() -> dict[str, Any]:
    """Build 18 traceable car descriptors without fabricating V161 dynamics."""
    roster = load_official_roster_v114()
    calibration = load_car_potential_calibration_v120()
    potential = build_car_potential_matrix_v120()

    by_team: dict[str, list[dict[str, Any]]] = {team: [] for team in OFFICIAL_TEAMS}
    for row in roster:
        team = row["team"]
        by_team[team].append({
            "car_id": row["driver"],
            "driver": row["driver"],
            "team": team,
            "driver_attributes": {
                key: int(row[key]) for key in DRIVER_ATTRIBUTES
            },
            "static_vehicle_reference": {
                "engine_supplier": calibration["chassis_teams"][team]["engine"],
                "engine_notes": dict(calibration["engine_notes"][
                    calibration["chassis_teams"][team]["engine"]
                ]),
                "chassis_notes": dict(calibration["chassis_teams"][team]["notes"]),
                "potential_by_gp": {
                    item["gp"]: item["car_gain_s_per_lap"]
                    for item in potential if item["team"] == team
                },
                "scope": "static_engine_and_chassis_only",
                "source": "V120_frozen_approved_workbook_transcription",
            },
            "motion_dynamics": None,
            "motion_readiness": "NOT_READY_MISSING_PHYSICAL_CALIBRATION",
            "lap_based_season_eligibility": "STATIC_V120_REFERENCE_READY",
            "missing_physical_inputs": list(MISSING_PHYSICAL_INPUTS),
        })

    if any(len(by_team[team]) != 3 for team in OFFICIAL_TEAMS):
        raise ValueError("V224 requires exactly three official drivers per team")

    cars = [car for team in OFFICIAL_TEAMS for car in by_team[team]]
    if len(cars) != 18 or len({car["car_id"] for car in cars}) != 18:
        raise ValueError("V224 requires exactly 18 unique official cars")
    if any(set(car["static_vehicle_reference"]["potential_by_gp"]) != set(OFFICIAL_GPS)
           for car in cars):
        raise ValueError("V224 static vehicle reference must cover all 18 Grand Prix")

    return {
        "schema_version": 1,
        "version": "V224",
        "provenance": PROVENANCE,
        "car_count": len(cars),
        "team_count": len(OFFICIAL_TEAMS),
        "grand_prix_count": len(OFFICIAL_GPS),
        "static_vehicle_reference_status": "VALIDATED_FROZEN",
        "physical_motion_status": "NOT_READY",
        "lap_based_season_status": "READY_V91_V92_V103_STATIC_PATH",
        "time_step_motion_required_for_lap_based_season": False,
        "physical_motion_missing": list(MISSING_PHYSICAL_INPUTS),
        "cars": cars,
        "limitations": [
            "V120 ratings and lap-time deltas are static engine/chassis potential, not physical force or speed measurements.",
            "The 12 driver ratings are not converted into vehicle acceleration, braking or maximum speed.",
            "No CarDynamicsV161 object is created until all three physical inputs have approved traceable values.",
            "No frozen rating, coefficient, weighting, sporting rule or historical version is modified.",
        ],
    }


__all__ = [
    "MISSING_PHYSICAL_INPUTS",
    "PROVENANCE",
    "build_vehicle_input_contract_v224",
]
