"""V459 — provisional game-only dynamics for the complete 18-car grid.

This is an explicitly provisional gameplay calibration. It is intentionally
separate from V120's frozen lap-time ratings and does not claim measured
vehicle physics. The bounded mappings below are initial game tuning values,
not conversions of V120 points into physical units.
"""
from __future__ import annotations

from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V120.f1_car_potential_generator_v120 import load_car_potential_calibration_v120
from V224.f1_vehicle_input_contract_v224 import build_vehicle_input_contract_v224
from V223.f1_circuit_motion_profile_adapter_v223 import (
    build_all_circuit_motion_profiles_v223,
)
from V161.f1_time_step_motion_engine_v161 import CarDynamicsV161

VERSION = "V459"
PROVENANCE = "PROVISIONAL_GAMEPLAY_CALIBRATION_NOT_MEASURED_PHYSICS"
BASELINE = {
    "max_accel_mps2": 5.0,
    "max_brake_mps2": 10.0,
    "max_speed_kmh": 320.0,
    "response_s": 0.35,
    "initial_speed_kmh": 100.0,
    "initial_distance_m": 0.0,
    "lateral_error_m": 0.0,
}


def build_provisional_car_dynamics_v459() -> dict[str, dict[str, Any]]:
    """Return bounded provisional dynamics for each of the 18 validated cars."""
    contract = build_vehicle_input_contract_v224()
    ratings = load_car_potential_calibration_v120()
    result: dict[str, dict[str, Any]] = {}
    for car in contract["cars"]:
        team = car["team"]
        chassis = ratings["chassis_teams"][team]["notes"]
        engine = ratings["engine_notes"][ratings["chassis_teams"][team]["engine"]]
        # These are gameplay tuning coefficients, not physical-unit conversions.
        power_torque = (engine["power"] + engine["torque"]) / 2.0
        accel = BASELINE["max_accel_mps2"] + (power_torque - 70.0) * 0.015
        braking = BASELINE["max_brake_mps2"] + (chassis["braking"] - 70.0) * 0.025
        top_speed = BASELINE["max_speed_kmh"] + (engine["power"] - 70.0) * 0.35 + (chassis["aerodynamics"] - 70.0) * 0.20
        response = BASELINE["response_s"] - (engine["exploitability"] - 70.0) * 0.002
        values = {
            **BASELINE,
            "max_accel_mps2": round(accel, 4),
            "max_brake_mps2": round(braking, 4),
            "max_speed_kmh": round(top_speed, 4),
            "response_s": round(response, 4),
        }
        dynamics = CarDynamicsV161(car_id=car["car_id"], **values)
        dynamics.validate()
        result[car["car_id"]] = {
            **values,
            "team": team,
            "provenance": PROVENANCE,
        }
    if len(result) != 18:
        raise ValueError("V459 must calibrate exactly 18 cars")
    if {row["team"] for row in result.values()} != set(OFFICIAL_TEAMS):
        raise ValueError("V459 must cover all six validated teams")
    return result


def build_provisional_motion_readiness_v459() -> dict[str, Any]:
    """Validate complete all-car and all-circuit inputs for V161 exploratory runs."""
    dynamics = build_provisional_car_dynamics_v459()
    profiles = build_all_circuit_motion_profiles_v223()
    if len(profiles) != len(OFFICIAL_GPS):
        raise ValueError("V459 requires all 18 official circuit profiles")
    if {profile.gp for profile in profiles} != set(OFFICIAL_GPS):
        raise ValueError("V459 circuit profile coverage differs from the official calendar")
    return {
        "version": VERSION,
        "car_count": len(dynamics),
        "team_count": len({row["team"] for row in dynamics.values()}),
        "circuit_count": len(profiles),
        "car_dynamics_status": "PROVISIONAL_GAMEPLAY_CALIBRATION_READY",
        "circuit_profile_status": "PROVISIONAL_V223_PROFILE_READY",
        "provenance": PROVENANCE,
        "v120_frozen_ratings_changed": False,
        "sporting_rules_changed": False,
        "production_duel_ready": False,
        "remaining_runtime_work": [
            "Generate explicit lateral target timelines for live cars.",
            "Connect V377, V393 and V404 to the live V261 race loop.",
            "Validate each circuit's gameplay corridor and swept-boundary handling.",
            "Tune provisional motion against race behaviour before production activation.",
        ],
    }


__all__ = [
    "VERSION", "PROVENANCE", "build_provisional_car_dynamics_v459",
    "build_provisional_motion_readiness_v459",
]
