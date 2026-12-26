"""V231 — join real circuit telemetry and FIA speed traps to all 18 tracks.

Measured values remain separate from per-car physics and from V229's provisional
no-DRS/no-tow speed target. This is an evidence overlay, not a force calibration.
"""
from __future__ import annotations

from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V229.f1_realistic_circuit_setup_speed_envelopes_v229 import (
    build_all_realistic_circuit_profiles_v229,
)
from V230.f1_regulatory_and_measured_vehicle_baseline_v230 import (
    load_measured_corner_telemetry_v230,
    load_regulatory_vehicle_baseline_v230,
)

FEATURES = (
    "strong_braking", "medium_braking", "fast_corner",
    "slow_corner", "acceleration_out_corner", "acceleration_relaunch",
)


def build_empirical_circuit_reference_v231() -> tuple[dict[str, Any], ...]:
    measured = load_measured_corner_telemetry_v230()
    by_circuit: dict[str, dict[str, Any]] = {}
    for row in measured["rows"]:
        by_circuit.setdefault(row["circuit"], {})[row["feature"]] = {
            "mean_speed_kmh": row["mean_speed_kmh"],
            "mean_deceleration_mps2": row["mean_deceleration_mps2"],
            "mean_acceleration_mps2": row["mean_acceleration_mps2"],
            "mean_throttle_pct": row["mean_throttle_pct"],
            "distance_m": row["distance_m"],
            "duration_s": row["duration_s"],
            "source": "V178_42_measured_reference_laps",
        }
    fia = load_regulatory_vehicle_baseline_v230()
    traps = {row["circuit"]: {
        "speed_trap_kmh": row["speed_trap_kmh"],
        "event": row["event"],
        "session": row["session"],
        "driver": row["driver"],
        "interpretation": row["interpretation"],
        "source": row["url"],
    } for row in fia["observed_fia_race_speed_traps"]}

    profiles = {row["gp"]: row for row in build_all_realistic_circuit_profiles_v229()}
    # Map source naming only where the identity is exact and unambiguous.
    aliases = {"Bahrain": "Bahreïn", "Silverstone": "Silverstone", "Spa": "Belgique",
               "Canada": "Canada", "Japan": "Japon", "Monza": "Monza", "Austria": "Autriche",
               "Australia": "Australia"}
    output = []
    for gp in OFFICIAL_GPS:
        profile = profiles[gp]
        source_name = next((name for name, official in aliases.items() if official == gp), None)
        corner = by_circuit.get(source_name, {}) if source_name else {}
        speed_trap = traps.get(source_name) if source_name else None
        output.append({
            "gp": gp,
            "venue": profile["venue"],
            "setup_baseline": profile["recommended_setup"],
            "provisional_speed_targets": profile["speed_targets_kmh"],
            "measured_2024_corner_reference": {
                "available": bool(corner),
                "circuit_source_name": source_name if corner else None,
                "lap_sample_scope": "six reference laps" if corner else None,
                "features": corner,
                "status": "MEASURED_2024_REFERENCE_NOT_GAME_CAR_SPEC" if corner else "NO_QUALITY_GATED_TELEMETRY_REFERENCE",
            },
            "fia_race_speed_trap_reference": speed_trap,
            "car_physics_status": "NOT_YET_IDENTIFIED_PER_GAME_TEAM",
        })
    if len(output) != 18 or tuple(row["gp"] for row in output) != OFFICIAL_GPS:
        raise ValueError("V231 must preserve the complete 18-GP calendar")
    return tuple(output)


def build_v231_readiness_report() -> dict[str, Any]:
    profiles = build_empirical_circuit_reference_v231()
    return {
        "version": "V231",
        "circuit_count": len(profiles),
        "circuits_with_measured_corner_telemetry": sum(
            row["measured_2024_corner_reference"]["available"] for row in profiles
        ),
        "circuits_with_fia_race_speed_trap": sum(
            row["fia_race_speed_trap_reference"] is not None for row in profiles
        ),
        "measured_feature_count": sum(
            len(row["measured_2024_corner_reference"]["features"]) for row in profiles
        ),
        "per_team_physical_calibration": "NOT_READY_PROPRIETARY_INPUTS_MISSING",
        "v229_setup_rules_changed": False,
        "frozen_v120_ratings_changed": False,
    }


__all__ = ["FEATURES", "build_empirical_circuit_reference_v231", "build_v231_readiness_report"]
