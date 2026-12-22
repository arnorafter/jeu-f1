"""V177 event-based braking and acceleration segmentation audit."""
from __future__ import annotations
from typing import Any

CIRCUITS = ("Bahrain", "Silverstone", "Spa")
FEATURES = (
    "strong_braking", "medium_braking", "fast_corner",
    "slow_corner", "acceleration_out_corner", "acceleration_relaunch",
)


def audit_event_based_six_features_v177(data: dict[str, Any]) -> dict[str, Any]:
    circuits = data["circuits"]
    if tuple(c["circuit"] for c in circuits) != CIRCUITS:
        raise ValueError("V177 requires Bahrain, Silverstone and Spa")
    if data["scope"]["laps"] != 18 or data["scope"]["laps_per_circuit"] != 6:
        raise ValueError("V177 must use the 18 synchronized reference laps")
    threshold = float(data["method"]["strong_medium_threshold_mps2"])
    if abs(threshold - 22.222222) > 1e-6:
        raise ValueError("Unexpected sample-derived strong/medium deceleration threshold")

    for circuit in circuits:
        summary = circuit["category_summary"]
        if set(summary) != set(FEATURES):
            raise ValueError(f"Six event categories missing for {circuit['circuit']}")
        if float(circuit["alignment_rmse_m"]) >= 10.0:
            raise ValueError(f"GPS alignment failed for {circuit['circuit']}")
        if float(circuit["mean_lap_coverage_pct"]) < 94.0:
            raise ValueError(f"Telemetry coverage too low for {circuit['circuit']}")
        if summary["strong_braking"]["mean_deceleration_mps2"] <= summary["medium_braking"]["mean_deceleration_mps2"]:
            raise ValueError(f"Strong braking is not separated from medium braking on {circuit['circuit']}")
        if summary["fast_corner"]["mean_speed_kmh"] <= summary["slow_corner"]["mean_speed_kmh"]:
            raise ValueError(f"Fast/slow corner speed ordering fails on {circuit['circuit']}")

    if data["governance"]["game_driver_scores_inferred"] or data["governance"]["coefficients_modified"]:
        raise ValueError("V177 must not infer game scores or modify coefficients")
    if not data["governance"]["acceleration_out_corner_needs_rework"]:
        raise ValueError("V177 must retain the acceleration-zone limitation")
    return {
        "circuits": len(circuits),
        "laps": int(data["scope"]["laps"]),
        "strong_medium_threshold_mps2": threshold,
        "global_feature_distances_m": {
            feature: float(data["global_summary"]["feature_summary"][feature]["distance_m"])
            for feature in FEATURES
        },
        "strong_braking_mean_decel_mps2": float(data["global_summary"]["feature_summary"]["strong_braking"]["mean_deceleration_mps2"]),
        "medium_braking_mean_decel_mps2": float(data["global_summary"]["feature_summary"]["medium_braking"]["mean_deceleration_mps2"]),
        "acceleration_out_corner_needs_rework": True,
        "pilot_seconds_calculated": False,
        "coefficients_modified": False,
    }


__all__ = ["FEATURES", "audit_event_based_six_features_v177"]
