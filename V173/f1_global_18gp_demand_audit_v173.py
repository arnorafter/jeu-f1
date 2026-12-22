"""V173: global 18-GP circuit-demand evidence audit.

Keeps continuous telemetry, aggregate-only indicators and missing telemetry
separate. It deliberately does not convert speed bands into corner exposure or
produce pilot seconds because the six direct pilot scores are not sourced.
"""
from __future__ import annotations
from typing import Any

EXPECTED_COUNTS = {"continuous": 13, "aggregate_only": 3, "none": 2}


def audit_global_demand_v173(manifest: dict[str, Any]) -> dict[str, Any]:
    circuits = manifest["circuits"]
    if len(circuits) != 18 or len({c["circuit"] for c in circuits}) != 18:
        raise ValueError("Expected exactly 18 unique championship circuits")
    counts = {k: sum(c["evidence"] == k for c in circuits) for k in EXPECTED_COUNTS}
    if counts != EXPECTED_COUNTS:
        raise ValueError(f"Unexpected evidence coverage: {counts}")

    total_length = sum(c["reference_length_m"] for c in circuits)
    geom_brake = sum(c["reference_length_m"] * c["geometry_braking_estimate_pct"] / 100 for c in circuits)
    geom_traction = sum(c["reference_length_m"] * c["geometry_traction_estimate_pct"] / 100 for c in circuits)

    continuous = [c for c in circuits if c["evidence"] == "continuous"]
    for c in continuous:
        required = (
            "brake_active_distance_pct", "full_throttle_distance_pct",
            "distance_below_100_kmh_pct", "distance_100_199_kmh_pct",
            "distance_200_plus_kmh_pct",
        )
        if any(c[k] is None for k in required):
            raise ValueError(f"Continuous telemetry is incomplete for {c['circuit']}")
        speed_sum = sum(c[k] for k in required[2:])
        if abs(speed_sum - 100.0) > 0.02:
            raise ValueError(f"Speed-band distance percentages do not sum to 100 for {c['circuit']}")

    measured_brake_m = sum(c["reference_length_m"] * c["brake_active_distance_pct"] / 100 for c in continuous)
    measured_full_throttle_m = sum(c["reference_length_m"] * c["full_throttle_distance_pct"] / 100 for c in continuous)
    measured_speed_bands_m = {
        key: sum(c["reference_length_m"] * c[key] / 100 for c in continuous)
        for key in ("distance_below_100_kmh_pct", "distance_100_199_kmh_pct", "distance_200_plus_kmh_pct")
    }

    for c in circuits:
        if c["evidence"] != "continuous" and (
            c["brake_active_distance_pct"] is not None or
            c["full_throttle_distance_pct"] is not None
        ):
            raise ValueError(f"Do not fabricate distance telemetry for {c['circuit']}")
    if manifest["pilot_context"]["six_direct_scores_available"]:
        raise ValueError("V173 must not claim six direct pilot scores are available")

    return {
        "circuits": 18,
        "reference_length_m": total_length,
        "evidence_counts": counts,
        "continuous_circuits": len(continuous),
        "continuous_telemetry": {
            "brake_active_distance_m": measured_brake_m,
            "full_throttle_distance_m": measured_full_throttle_m,
            "speed_band_distance_m": measured_speed_bands_m,
        },
        "all_18_geometry_estimates_only": {
            "braking_estimate_m": geom_brake,
            "traction_estimate_m": geom_traction,
        },
        "six_direct_pilot_scores_available": False,
        "pilot_seconds_calculated": False,
        "coefficients_optimized": False,
    }


__all__ = ["audit_global_demand_v173"]
