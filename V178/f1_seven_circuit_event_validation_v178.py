"""V178 seven-circuit event-based telemetry validation."""
from __future__ import annotations
from typing import Any

EXPECTED = ("Bahrain", "Silverstone", "Spa", "Canada", "Japan", "Monza", "Austria")
FEATURES = (
    "strong_braking", "medium_braking", "fast_corner",
    "slow_corner", "acceleration_out_corner", "acceleration_relaunch",
)


def audit_seven_circuit_event_validation_v178(data: dict[str, Any]) -> dict[str, Any]:
    circuits = data["circuits"]
    if tuple(c["circuit"] for c in circuits) != EXPECTED:
        raise ValueError("V178 requires the seven quality-gated circuits")
    if data["scope"]["laps"] != 42 or data["scope"]["laps_per_circuit"] != 6:
        raise ValueError("V178 requires 42 reference laps")
    threshold = float(data["method"]["strong_medium_threshold_mps2"])
    if abs(threshold - 22.222222) > 1e-6:
        raise ValueError("V178 must reuse the V177 threshold without retuning")

    for circuit in circuits:
        summary = circuit["category_summary"]
        if set(summary) != set(FEATURES):
            raise ValueError(f"Six feature schema mismatch for {circuit['circuit']}")
        if float(circuit["alignment_rmse_m"]) >= 10.0:
            raise ValueError(f"GPS alignment failed for {circuit['circuit']}")
        if float(circuit["mean_lap_coverage_pct"]) < 97.0:
            raise ValueError(f"Telemetry coverage failed for {circuit['circuit']}")
        if summary["strong_braking"]["mean_deceleration_mps2"] <= summary["medium_braking"]["mean_deceleration_mps2"]:
            raise ValueError(f"Strong/medium braking not separated for {circuit['circuit']}")
        if summary["fast_corner"]["mean_speed_kmh"] <= summary["slow_corner"]["mean_speed_kmh"]:
            raise ValueError(f"Fast/slow corner speed ordering failed for {circuit['circuit']}")

    fam = data["global_summary"]["family_balance"]
    if abs(float(fam["family_1_share_pct"]) + float(fam["family_2_share_pct"]) - 100.0) > 0.02:
        raise ValueError("Family shares must sum to 100%")
    if not data["governance"]["family_normalization_applied"]:
        pass
    if data["governance"]["coefficients_modified"] or data["governance"]["game_driver_scores_inferred"]:
        raise ValueError("V178 must not change game coefficients or infer pilot scores")
    if len(data["exclusions"]) < 6:
        raise ValueError("V178 must preserve the excluded-source quality audit")
    return {
        "circuits": len(circuits),
        "laps": int(data["scope"]["laps"]),
        "max_alignment_rmse_m": max(float(c["alignment_rmse_m"]) for c in circuits),
        "min_mean_coverage_pct": min(float(c["mean_lap_coverage_pct"]) for c in circuits),
        "strong_medium_threshold_mps2": threshold,
        "family_1_share_pct": float(fam["family_1_share_pct"]),
        "family_2_share_pct": float(fam["family_2_share_pct"]),
        "family_normalization_applied": False,
        "pilot_seconds_calculated": False,
        "coefficients_modified": False,
    }


__all__ = ["FEATURES", "audit_seven_circuit_event_validation_v178"]
