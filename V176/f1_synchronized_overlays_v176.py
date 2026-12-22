"""V176 synchronized GPS/car_data telemetry overlay audit."""
from __future__ import annotations
from typing import Any

CIRCUITS = ("Bahrain", "Silverstone", "Spa")
CATEGORIES = (
    "strong_braking", "medium_braking", "fast_corner",
    "slow_corner", "acceleration_out_corner", "acceleration_relaunch",
)


def audit_synchronized_overlays_v176(data: dict[str, Any]) -> dict[str, Any]:
    circuits = data["circuits"]
    if tuple(c["circuit"] for c in circuits) != CIRCUITS:
        raise ValueError("V176 requires Bahrain, Silverstone and Spa in order")
    total_laps = 0
    coverage = []
    for circuit in circuits:
        laps = circuit["selected_laps"]
        if len(laps) != 6:
            raise ValueError(f"{circuit['circuit']} must contain six telemetry reference laps")
        if float(circuit["alignment_rmse_m"]) >= 10.0:
            raise ValueError(f"GPS-to-centreline alignment is not sufficiently close for {circuit['circuit']}")
        if set(circuit["category_summary"]) != set(CATEGORIES):
            raise ValueError(f"Six geometry feature overlays missing for {circuit['circuit']}")
        for lap in laps:
            if float(lap["telemetry_coverage_pct"]) < 94.0:
                raise ValueError("A selected lap has less than 94% car_data interval coverage")
            if int(lap["gps_samples"]) < 300 or int(lap["car_samples"]) < 300:
                raise ValueError("A selected lap has insufficient synchronized samples")
            coverage.append(float(lap["telemetry_coverage_pct"]))
        total_laps += len(laps)

    bahrain_medium = circuits[0]["category_summary"]["medium_braking"]
    silverstone_medium = circuits[1]["category_summary"]["medium_braking"]
    mismatch = (
        float(bahrain_medium["brake_active_pct_of_time"]) < 10.0
        and float(silverstone_medium["brake_active_pct_of_time"]) < 10.0
        and float(bahrain_medium["full_throttle_pct_of_time"]) > 80.0
        and float(silverstone_medium["full_throttle_pct_of_time"]) > 80.0
    )
    if not mismatch:
        raise ValueError("Expected V174 medium-braking proxy mismatch not reproduced")
    if data["scope"]["game_driver_scores_used"] or data["conclusion"]["no_2024_driver_used_as_game_driver"] is False:
        raise ValueError("2024 telemetry samples must never be treated as game-driver ratings")
    if not data["conclusion"]["no_game_coefficients_or_rules_modified"]:
        raise ValueError("V176 must not modify game coefficients or rules")
    return {
        "circuits": len(circuits),
        "laps": total_laps,
        "mean_telemetry_coverage_pct": sum(coverage) / len(coverage),
        "max_alignment_rmse_m": max(float(c["alignment_rmse_m"]) for c in circuits),
        "medium_braking_proxy_mismatch_confirmed": mismatch,
        "pilot_seconds_calculated": False,
        "game_coefficients_modified": False,
    }


__all__ = ["audit_synchronized_overlays_v176"]
