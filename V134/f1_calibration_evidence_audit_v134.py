"""V134 — audit of evidence available to calibrate per-portion speeds.

This is an evidence audit only. It deliberately publishes no production speed
coefficients and does not change V132's provisional V0 category references.
"""
from __future__ import annotations

from typing import Any

_EVIDENCE = {
    "source_workbook": "Calibration_empirique_F1_donnees_reelles_v2.xlsx",
    "coverage": {
        "game_circuit_count": 18,
        "telemetry_circuit_count": 16,
        "raw_car_data_circuit_count": 13,
        "aggregated_only_circuit_count": 3,
        "continuous_telemetry_missing_circuit_count": 2,
        "aggregated_only_circuits": ["Bahreïn", "Silverstone", "Belgique"],
        "continuous_telemetry_missing_circuits": ["Hockenheim", "Nürburgring"],
        "archive_notes": [
            "The initial TELEMETRIE archive folder named austin is Miami and is excluded; the v9 DONNEES archive austin folder is the correct Austin/COTA qualifying session and is retained.",
            "The merged raw car_data coverage is 13 unique circuits.",
            "Bahrain is completed from a separate existing workbook; it is not in the v9 raw archive.",
        ],
    },
    "geometry_vs_telemetry_correlations": {
        "braking_distance_share": {
            "pearson_r": 0.111,
            "sample_circuit_count": 13,
            "interpretation": "weak relationship; geometry alone is not a reliable braking-distance proxy",
        },
        "braking_active_time_share": {
            "pearson_r": -0.028,
            "sample_circuit_count": 16,
            "interpretation": "no meaningful linear relationship in the available sample",
        },
        "full_throttle_distance_share": {
            "pearson_r": -0.385,
            "sample_circuit_count": 13,
            "interpretation": "negative relationship; geometry-only traction proxy is not accepted",
        },
    },
    "four_category_global_fit_diagnostic": {
        "method": "non-negative least squares; 16 qualifying anchors minus 1.000 s; four category distances; no intercept",
        "fitted_speed_kmh": {
            "slow": 124.500,
            "medium": 171.432,
            "fast": 251.628,
            "straight": 285.894,
        },
        "rmse_s": 5.602,
        "mae_s": 5.086,
        "maximum_absolute_error_s": 11.019,
        "status": "rejected_diagnostic_only_not_production",
        "reason": "A single speed per geometric category cannot reproduce the 16 circuit anchors with acceptable residuals.",
    },
    "production_policy": {
        "calibration_ready": False,
        "production_coefficients_published": False,
        "simulation_started": False,
        "v132_provisional_category_speeds_must_remain_unchanged": True,
        "radius_to_speed_law_approved": False,
        "braking_and_traction_are_overlays_not_extra_physical_segments": True,
    },
    "next_required_work": [
        "Align actual qualifying GPS position/speed samples to the 1,350 geometric portions.",
        "Filter valid dry laps and preserve rain/traffic/tyre-condition flags.",
        "Estimate speed distributions per portion across several representative circuits.",
        "Validate with held-out circuits and publish residuals before replacing provisional V0 category speeds.",
        "Keep braking and traction as separate overlapping exposures; do not infer them from geometry alone.",
    ],
}


def build_calibration_evidence_audit_v134() -> dict[str, Any]:
    """Return a read-only evidence report; never change production calibration."""
    import copy

    report = copy.deepcopy(_EVIDENCE)
    report.update({
        "audit_version": "V134",
        "scope": "calibration_evidence_only_no_production_physics_changes",
    })
    return report


__all__ = ["build_calibration_evidence_audit_v134"]
