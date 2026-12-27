"""V130 — circuit base-lap generator from four physical track portions.

This module produces a neutral perfect-car base only. It does not apply team,
engine, chassis, setup or driver effects except in the explicit V120 composition
helper. Braking and traction are overlapping exposures, never extra segments.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115
from V120.f1_car_potential_generator_v120 import calculate_team_gp_car_potential_v120

DATA_FILE = Path(__file__).with_name("base_chrono_reference_v130.json")
SEGMENTS = ("slow", "medium", "fast", "straight")
TOLERANCE = 1e-8


def load_base_chrono_reference_v130() -> dict[str, Any]:
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1:
        raise ValueError("V130 unsupported base chrono reference schema")
    method = data.get("method", {})
    if method.get("perfect_car_offset_s") != -1.0:
        raise ValueError("V130 perfect-car anchor must remain exactly 1.000 s below the approved qualifying anchor")
    if tuple(method.get("physical_segments", ())) != SEGMENTS:
        raise ValueError("V130 physical segment definition has changed")
    if method.get("overlay_policy") != "braking and traction are overlapping exposures and are not added as extra physical segment times":
        raise ValueError("V130 braking/traction overlays must not be added as physical segments")
    speeds = method.get("segment_speed_reference_kmh", {})
    if set(speeds) != set(SEGMENTS) or any(not isinstance(v, (int, float)) or v <= 0 for v in speeds.values()):
        raise ValueError("V130 segment speed references are incomplete")
    circuits = data.get("circuits", {})
    if not isinstance(circuits, dict) or len(circuits) != 18:
        raise ValueError("V130 requires qualifying reference anchors for all 18 official circuits")
    if set(circuits) != set(OFFICIAL_GPS) or data.get("missing_circuits") != []:
        raise ValueError("V130 qualifying anchors must cover the exact 18-GP calendar")
    for gp, reference in circuits.items():
        if reference.get("anchor_source_year", 2024) != 2024 and reference.get("anchor_session") != "Q2":
            raise ValueError(f"V130 historical anchor for {gp} must use Q2")
    return data


def _build_segment_times_v130(gp: str, geometry: dict[str, Any], reference: dict[str, Any], method: dict[str, Any]) -> dict[str, float]:
    lap_length_m = geometry["lap_length_km"] * 1000.0
    shares = {
        "straight": geometry["straight_pct"] / 100.0,
        "fast": geometry["fast_corner_pct"] / 100.0,
        "medium": geometry["medium_corner_pct"] / 100.0,
        "slow": geometry["slow_corner_pct"] / 100.0,
    }
    raw_times = {
        segment: (lap_length_m * shares[segment]) / (method["segment_speed_reference_kmh"][segment] / 3.6)
        for segment in SEGMENTS
    }
    raw_total = sum(raw_times.values())
    target = reference["best_qualifying_lap_s"] + method["perfect_car_offset_s"]
    if target <= 0 or raw_total <= 0:
        raise ValueError(f"V130 invalid base chrono for {gp}")
    scale = target / raw_total
    return {segment: raw_times[segment] * scale for segment in SEGMENTS}


def calculate_circuit_base_chrono_v130(gp: str) -> dict[str, Any]:
    """Return neutral perfect-car base time and its four physical segment times."""
    data = load_base_chrono_reference_v130()
    if gp not in data["circuits"]:
        if gp in data.get("missing_circuits", []):
            raise ValueError(f"V130 no 2024 qualifying anchor is available for {gp}")
        raise ValueError(f"V130 unknown Grand Prix: {gp!r}")
    geometry_by_gp = {row["gp"]: row for row in load_simplified_circuit_geometry_v115()}
    if gp not in geometry_by_gp:
        raise ValueError(f"V130 missing circuit geometry for {gp}")
    reference = data["circuits"][gp]
    segment_times = _build_segment_times_v130(gp, geometry_by_gp[gp], reference, data["method"])
    base = reference["best_qualifying_lap_s"] + data["method"]["perfect_car_offset_s"]
    if abs(sum(segment_times.values()) - base) > TOLERANCE:
        raise ValueError(f"V130 segment times do not reconcile to the base chrono for {gp}")
    return {
        "gp": gp,
        "best_qualifying_lap_2024_s": reference["best_qualifying_lap_s"] if reference.get("anchor_source_year", 2024) == 2024 else None,
        "anchor_qualifying_lap_s": reference["best_qualifying_lap_s"],
        "anchor_source_year": reference.get("anchor_source_year", 2024),
        "anchor_session": reference.get("anchor_session", "2024 qualifying reference"),
        "anchor_source_url": reference.get("anchor_source_url"),
        "perfect_car_offset_s": data["method"]["perfect_car_offset_s"],
        "base_chrono_s": base,
        "segment_times_s": segment_times,
        "overlay_exposures": ["braking", "traction"],
        "status": "calibrated_anchor_with_provisional_segment_distribution",
        "source_driver": reference.get("driver"),
        "anchor_source_description": reference.get("anchor_source_description"),
        "scope": "neutral_circuit_base_only_no_team_setup_or_driver_effects",
    }


def calculate_team_car_chrono_v130(team: str, gp: str) -> dict[str, Any]:
    """Apply the frozen V120 engine/chassis gain to the neutral circuit base."""
    if team not in OFFICIAL_TEAMS:
        raise ValueError(f"V130 unknown team: {team!r}")
    base = calculate_circuit_base_chrono_v130(gp)
    potential = calculate_team_gp_car_potential_v120(team, gp)
    gain = potential["car_gain_s_per_lap"]
    return {
        **base,
        "team": team,
        "engine_gain_s_per_lap": potential["engine_gain_s_per_lap"],
        "chassis_gain_s_per_lap": potential["chassis_gain_s_per_lap"],
        "car_gain_s_per_lap": gain,
        "chrono_after_car_s": base["base_chrono_s"] - gain,
        "sign_convention": "positive_gain_reduces_lap_time; negative_gain_increases_lap_time",
        "scope": "base_plus_frozen_v120_engine_chassis_only_setup_and_driver_not_applied",
    }


def build_base_chrono_matrix_v130() -> tuple[dict[str, Any], ...]:
    """Return all 18 anchored base laps in official calendar order."""
    rows = tuple(calculate_circuit_base_chrono_v130(gp) for gp in OFFICIAL_GPS)
    if len(rows) != 18:
        raise ValueError(f"V130 expected 18 anchored circuits, found {len(rows)}")
    return rows


def build_team_car_chrono_matrix_v130() -> tuple[dict[str, Any], ...]:
    rows = tuple(
        calculate_team_car_chrono_v130(team, gp)
        for gp in OFFICIAL_GPS
        for team in OFFICIAL_TEAMS
    )
    if len(rows) != 108:
        raise ValueError(f"V130 expected 108 team/circuit cells, found {len(rows)}")
    return rows


__all__ = [
    "load_base_chrono_reference_v130",
    "calculate_circuit_base_chrono_v130",
    "calculate_team_car_chrono_v130",
    "build_base_chrono_matrix_v130",
    "build_team_car_chrono_matrix_v130",
]
