"""V120 — exact static engine/chassis potential from the frozen approved workbook."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS

ROOT = Path(__file__).resolve().parents[1]
CALIBRATION_FILE = Path(__file__).with_name("car_potential_calibration_v120.json")
ENGINE_KEYS = ("power", "torque", "energy_efficiency", "exploitability")
CHASSIS_KEYS = ("aerodynamics", "balance", "fast_corners", "slow_corners", "braking", "traction")
TOLERANCE = 1e-10


def load_car_potential_calibration_v120() -> dict[str, Any]:
    """Load and fully verify the frozen 18-GP × 6-team source matrix."""
    if not CALIBRATION_FILE.is_file():
        raise FileNotFoundError("V120 approved car-potential calibration file is missing")
    data = json.loads(CALIBRATION_FILE.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1:
        raise ValueError("V120 unsupported calibration schema")
    source = data.get("source", {})
    method = data.get("method", {})
    if source.get("status") != "frozen_approved" or source.get("approved_date") != "2026-12-19":
        raise ValueError("V120 calibration source is not the approved frozen reference")
    if (method.get("neutral_point") != 70
            or method.get("engine_coefficient_s_per_point") != 0.04
            or method.get("chassis_coefficient_s_per_point") != 0.02
            or method.get("scope") != "static_engine_and_chassis_only"):
        raise ValueError("V120 frozen calculation method has changed")

    engines = data.get("engine_notes")
    chassis = data.get("chassis_teams")
    gps = data.get("grand_prix")
    if not isinstance(engines, dict) or set(engines) != {"Ferrari", "Honda", "Mercedes", "Renault"}:
        raise ValueError("V120 engine supplier notes do not match the approved four suppliers")
    if not isinstance(chassis, dict) or set(chassis) != set(OFFICIAL_TEAMS):
        raise ValueError("V120 chassis notes do not match the six validated teams")
    if not isinstance(gps, list) or len(gps) != 18:
        raise ValueError("V120 requires exactly 18 Grand Prix weight profiles")
    if tuple(item.get("gp") for item in gps) != OFFICIAL_GPS:
        raise ValueError("V120 GP weight profiles do not match the validated calendar")

    for supplier, notes in engines.items():
        if set(notes) != set(ENGINE_KEYS) or any(type(v) is not int or not 60 <= v <= 100 for v in notes.values()):
            raise ValueError(f"V120 invalid engine notes for {supplier}")
    for team, profile in chassis.items():
        if profile.get("engine") not in engines or set(profile.get("notes", {})) != set(CHASSIS_KEYS):
            raise ValueError(f"V120 invalid chassis profile for {team}")
        if any(type(v) is not int or not 60 <= v <= 100 for v in profile["notes"].values()):
            raise ValueError(f"V120 invalid chassis notes for {team}")

    for gp in gps:
        weights = gp.get("weights", {})
        if set(weights.get("engine", {})) != set(ENGINE_KEYS) or set(weights.get("chassis", {})) != set(CHASSIS_KEYS):
            raise ValueError(f"V120 incomplete normalized weights for {gp.get('gp')}")
        all_weights = list(weights["engine"].values()) + list(weights["chassis"].values())
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0 for v in all_weights):
            raise ValueError(f"V120 invalid normalized weights for {gp.get('gp')}")
        if set(gp.get("reference_by_team", {})) != set(OFFICIAL_TEAMS):
            raise ValueError(f"V120 missing expected reference cells for {gp.get('gp')}")

    return data


def _calculate_from_data_v120(data: dict[str, Any], team: str, gp_name: str) -> dict[str, Any]:
    if team not in OFFICIAL_TEAMS:
        raise ValueError(f"V120 unknown team: {team!r}")
    gp = next((item for item in data["grand_prix"] if item["gp"] == gp_name), None)
    if gp is None:
        raise ValueError(f"V120 unknown Grand Prix: {gp_name!r}")

    chassis = data["chassis_teams"][team]
    engine = data["engine_notes"][chassis["engine"]]
    engine_gain = sum(
        data["method"]["engine_coefficient_s_per_point"]
        * (engine[key] - data["method"]["neutral_point"])
        * gp["weights"]["engine"][key]
        for key in ENGINE_KEYS
    )
    chassis_gain = sum(
        data["method"]["chassis_coefficient_s_per_point"]
        * (chassis["notes"][key] - data["method"]["neutral_point"])
        * gp["weights"]["chassis"][key]
        for key in CHASSIS_KEYS
    )
    total = engine_gain + chassis_gain
    reference = gp["reference_by_team"][team]
    for actual, expected, label in (
        (engine_gain, reference["engine_s_per_lap"], "engine"),
        (chassis_gain, reference["chassis_s_per_lap"], "chassis"),
        (total, reference["car_s_per_lap"], "car"),
    ):
        if abs(actual - expected) > TOLERANCE:
            raise ValueError(f"V120 {label} calculation differs from the frozen workbook for {team} / {gp_name}")

    return {
        "gp": gp_name,
        "team": team,
        "engine_supplier": chassis["engine"],
        "engine_gain_s_per_lap": engine_gain,
        "chassis_gain_s_per_lap": chassis_gain,
        "car_gain_s_per_lap": total,
        "sign_convention": "positive_is_time_gained_negative_is_time_lost",
        "scope": "static_engine_and_chassis_only",
    }


def calculate_team_gp_car_potential_v120(team: str, gp_name: str) -> dict[str, Any]:
    """Return frozen static engine/chassis gain per lap; positive means time gained."""
    return _calculate_from_data_v120(load_car_potential_calibration_v120(), team, gp_name)


def get_gp_car_potential_v120(gp_name: str) -> dict[str, dict[str, Any]]:
    """Return all six teams' frozen potential for one GP from a single data load."""
    data = load_car_potential_calibration_v120()
    if gp_name not in OFFICIAL_GPS:
        raise ValueError(f"V120 unknown Grand Prix: {gp_name!r}")
    return {
        team: _calculate_from_data_v120(data, team, gp_name)
        for team in OFFICIAL_TEAMS
    }


def build_car_potential_matrix_v120() -> tuple[dict[str, Any], ...]:
    """Recalculate all 108 team/GP cells and match every frozen reference cell."""
    data = load_car_potential_calibration_v120()
    matrix = tuple(
        _calculate_from_data_v120(data, team, gp)
        for gp in OFFICIAL_GPS
        for team in OFFICIAL_TEAMS
    )
    if len(matrix) != 108:
        raise ValueError("V120 matrix must contain exactly 108 team/GP cells")
    for team in OFFICIAL_TEAMS:
        mean = sum(row["car_gain_s_per_lap"] for row in matrix if row["team"] == team) / 18
        if abs(mean) > TOLERANCE:
            raise ValueError(f"V120 seasonal mean is not neutral for {team}: {mean}")
    return matrix


def get_team_car_potential_v120(team: str) -> tuple[dict[str, Any], ...]:
    """Return one team's 18 GP values in official calendar order."""
    if team not in OFFICIAL_TEAMS:
        raise ValueError(f"V120 unknown team: {team!r}")
    data = load_car_potential_calibration_v120()
    return tuple(_calculate_from_data_v120(data, team, gp) for gp in OFFICIAL_GPS)


__all__ = [
    "load_car_potential_calibration_v120",
    "calculate_team_gp_car_potential_v120",
    "build_car_potential_matrix_v120",
    "get_team_car_potential_v120",
    "get_gp_car_potential_v120",
]
