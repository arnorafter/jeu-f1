"""V230 — verified 2024 F1 regulatory facts and empirical telemetry references.

This module deliberately distinguishes common FIA regulatory constraints,
observed event measurements, and unpublished team-specific physical data.
It never converts any of them into unsupported per-team force coefficients.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REGULATORY_FILE = Path(__file__).with_name("f1_2024_regulatory_vehicle_baseline_v230.json")
V178_CSV = ROOT / "V178" / "seven_circuit_event_validation_v178.csv"
EXPECTED_TELEMETRY_CIRCUITS = (
    "Bahrain", "Silverstone", "Spa", "Canada", "Japan", "Monza", "Austria"
)


def load_regulatory_vehicle_baseline_v230() -> dict[str, Any]:
    payload = json.loads(REGULATORY_FILE.read_text(encoding="utf-8"))
    if payload.get("schema_version") != 1 or payload.get("reference_era") != "2024 FIA Formula One technical regulations":
        raise ValueError("Unsupported V230 regulatory baseline")
    facts = payload["regulatory_constraints"]
    expected = {
        "minimum_car_mass_without_fuel_kg": 798,
        "minimum_power_unit_mass_kg": 151,
        "ice_displacement_l": 1.6,
        "ice_cylinders": 6,
        "maximum_fuel_mass_flow_kg_per_hour": 100,
        "maximum_mguk_power_kw": 120,
    }
    for key, value in expected.items():
        if facts[key]["value"] != value:
            raise ValueError(f"V230 regulatory fact mismatch: {key}")
        if not facts[key].get("url", "").startswith("https://api.fia.com/"):
            raise ValueError(f"V230 fact lacks official FIA source: {key}")
    if len(payload["observed_fia_race_speed_traps"]) != 2:
        raise ValueError("V230 expected two official FIA speed-trap references")
    return payload


def load_measured_corner_telemetry_v230() -> dict[str, Any]:
    """Load V178's six-lap-per-circuit measured summaries for seven circuits."""
    if not V178_CSV.is_file():
        raise FileNotFoundError("V178 measured telemetry summary is missing")
    rows = []
    with V178_CSV.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            rows.append({
                "circuit": row["circuit"],
                "feature": row["feature"],
                "distance_m": float(row["distance_m"]),
                "duration_s": float(row["duration_s"]),
                "mean_deceleration_mps2": float(row["mean_deceleration_mps2"]),
                "mean_acceleration_mps2": float(row["mean_acceleration_mps2"]),
                "mean_speed_kmh": float(row["mean_speed_kmh"]),
                "mean_throttle_pct": float(row["mean_throttle_pct"]),
            })
    circuits = tuple(dict.fromkeys(row["circuit"] for row in rows))
    if circuits != EXPECTED_TELEMETRY_CIRCUITS:
        raise ValueError("V230 telemetry circuit coverage does not match the quality-gated V178 set")
    if len(rows) != 42:
        raise ValueError(f"V230 expected 42 measured feature summaries, found {len(rows)}")
    if any(not 0 <= row["mean_speed_kmh"] <= 360 for row in rows):
        raise ValueError("V230 measured speed outside expected physical range")
    if any(not 0 <= row["mean_throttle_pct"] <= 100 for row in rows):
        raise ValueError("V230 throttle outside 0..100")
    return {
        "source": "V178/seven_circuit_event_validation_v178.csv",
        "session_scope": "42 reference laps; six laps per circuit",
        "circuits": list(circuits),
        "circuit_count": len(circuits),
        "feature_count": len(rows),
        "rows": rows,
        "interpretation": (
            "Measured 2024 telemetry aggregates by track feature. These are "
            "circuit reference measurements, not team-specific vehicle specifications "
            "and not the game's 18-driver data."
        ),
        "excluded_from_inference": [
            "wheel torque", "engine power", "dry vehicle mass", "drag area",
            "tyre friction coefficient", "normal load", "brake force",
        ],
    }


def build_v230_vehicle_evidence_report() -> dict[str, Any]:
    regulatory = load_regulatory_vehicle_baseline_v230()
    telemetry = load_measured_corner_telemetry_v230()
    return {
        "version": "V230",
        "reference_era": regulatory["reference_era"],
        "regulatory_fact_count": len(regulatory["regulatory_constraints"]),
        "observed_fia_speed_trap_count": len(regulatory["observed_fia_race_speed_traps"]),
        "measured_telemetry_circuit_count": telemetry["circuit_count"],
        "measured_telemetry_feature_count": telemetry["feature_count"],
        "team_specific_power_and_torque": "NOT_PUBLICLY_VERIFIED",
        "team_specific_drag_downforce_and_mass": "NOT_PUBLICLY_VERIFIED",
        "physical_force_calibration_ready": False,
        "regulatory_baseline": regulatory,
        "measured_circuit_telemetry": telemetry,
        "governance": {
            "v120_frozen_engine_chassis_ratings_changed": False,
            "v228_physical_values_fabricated": False,
            "mixed_era_game_drivers_relabelled_as_2024_drivers": False,
        },
    }


__all__ = [
    "load_regulatory_vehicle_baseline_v230",
    "load_measured_corner_telemetry_v230",
    "build_v230_vehicle_evidence_report",
]
