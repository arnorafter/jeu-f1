"""V228 — traceable physical-characteristics register for all 18 game cars.

The register joins only approved static V120 engine/chassis ratings. Physical
quantities remain null until a car-specific, reviewable source is supplied.
It is an intake contract, not a fabricated calibration.
"""
from __future__ import annotations

from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS, load_official_roster_v114
from V120.f1_car_potential_generator_v120 import (
    build_car_potential_matrix_v120,
    load_car_potential_calibration_v120,
)

MOTION_FIELDS = (
    "max_accel_mps2",
    "max_brake_mps2",
    "max_speed_kmh",
    "response_s",
)
FORCE_FIELDS = (
    "wheel_torque_nm",
    "engine_power_w",
    "gear_ratio",
    "effective_wheel_radius_m",
    "tyre_friction_coefficient",
    "normal_load_n",
    "brake_force_n",
    "dry_vehicle_mass_kg",
    "aerodynamic_drag_area_m2",
)
ALL_PHYSICAL_FIELDS = MOTION_FIELDS + FORCE_FIELDS


def build_vehicle_physical_register_v228() -> dict[str, Any]:
    """Return 18 official car records with frozen known values and explicit gaps."""
    roster = load_official_roster_v114()
    calibration = load_car_potential_calibration_v120()
    potential = build_car_potential_matrix_v120()
    potential_by_team: dict[str, dict[str, float]] = {team: {} for team in OFFICIAL_TEAMS}
    for row in potential:
        potential_by_team[row["team"]][row["gp"]] = float(row["car_gain_s_per_lap"])

    cars = []
    for row in roster:
        team = row["team"]
        engine = calibration["chassis_teams"][team]["engine"]
        cars.append({
            "car_id": row["driver"],
            "driver": row["driver"],
            "team": team,
            "known_static_characteristics": {
                "engine_supplier": engine,
                "engine_ratings": dict(calibration["engine_notes"][engine]),
                "chassis_ratings": dict(calibration["chassis_teams"][team]["notes"]),
                "static_potential_s_per_lap_by_gp": dict(potential_by_team[team]),
                "source": "V120_frozen_approved_workbook_transcription",
                "scope": "STATIC_ENGINE_CHASSIS_RATINGS_AND_LAP_POTENTIAL_ONLY",
            },
            "physical_characteristics": {field: None for field in ALL_PHYSICAL_FIELDS},
            "evidence": {field: None for field in ALL_PHYSICAL_FIELDS},
            "missing_physical_fields": list(ALL_PHYSICAL_FIELDS),
            "status": "WAITING_FOR_TRACEABLE_PHYSICAL_DATA",
        })

    if len(cars) != 18 or len({car["car_id"] for car in cars}) != 18:
        raise ValueError("V228 requires exactly 18 unique official cars")
    if any(len(car["known_static_characteristics"]["static_potential_s_per_lap_by_gp"]) != 18
           for car in cars):
        raise ValueError("V228 requires the frozen 18-GP static potential for every car")
    if any(set(car["physical_characteristics"]) != set(ALL_PHYSICAL_FIELDS)
           for car in cars):
        raise ValueError("V228 physical intake schema is incomplete")

    return {
        "version": "V228",
        "team_count": len(OFFICIAL_TEAMS),
        "car_count": len(cars),
        "static_reference_status": "FROZEN_V120_REUSED_WITHOUT_CHANGE",
        "physical_calibration_status": "NOT_READY_NO_APPROVED_PHYSICAL_VALUES",
        "physical_fields": list(ALL_PHYSICAL_FIELDS),
        "motion_fields": list(MOTION_FIELDS),
        "force_fields": list(FORCE_FIELDS),
        "cars": cars,
        "acceptance_policy": [
            "Every numeric physical value requires a source reference and unit.",
            "A source must identify the relevant car specification or a justified team-wide specification.",
            "A value inferred from driver ratings, static lap-time potential, modern telemetry of unrelated drivers, or synthetic tests is rejected.",
            "Do not promote a car to motion-ready until all four motion fields are populated and reviewed.",
            "Do not promote force-balance readiness until all nine force fields are populated and reviewed.",
        ],
        "governance": {
            "frozen_v120_values_changed": False,
            "driver_ratings_changed": False,
            "sporting_rules_changed": False,
            "historical_versions_overwritten": False,
        },
    }


__all__ = ["MOTION_FIELDS", "FORCE_FIELDS", "ALL_PHYSICAL_FIELDS",
           "build_vehicle_physical_register_v228"]
