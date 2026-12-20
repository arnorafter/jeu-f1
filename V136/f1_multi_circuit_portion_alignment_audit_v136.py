"""V136 — multi-circuit audit of GPS-to-portion alignment quality.

COTA and Monza pass the pilot alignment gate; Abu Dhabi is rejected due to
its geometry length mismatch and higher alignment residual. No production
calibration is changed.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

_REPORT = {
    "alignment_quality_gate": {
        "maximum_rmse_m": 10.0,
        "maximum_absolute_length_difference_vs_geojson_pct": 1.0,
        "point_coverage_required": "all points assigned exactly once",
    },
    "circuits": [
        {
            "gp": "États-Unis",
            "label": "Austin / COTA",
            "status": "accepted_for_pilot",
            "track_point_count": 1102,
            "track_length_m": 5507.537,
            "geometry_length_difference_vs_geojson_pct": -0.117,
            "portion_sequence_start_index": 1080,
            "lap_start_index": 6,
            "circular_offset_points": 28,
            "alignment_rmse_m": 6.7,
            "similarity_scale": 1.002,
            "portion_point_coverage": {"unassigned": 0, "overlap": 0},
            "sample_lap_count": 6,
            "weather_rainfall": 0,
        },
        {
            "gp": "Monza",
            "label": "Monza",
            "status": "accepted_for_pilot",
            "track_point_count": 1159,
            "track_length_m": 5790.202,
            "geometry_length_difference_vs_geojson_pct": -0.048,
            "portion_sequence_start_index": 1103,
            "lap_start_index": 7,
            "circular_offset_points": 63,
            "alignment_rmse_m": 8.55,
            "similarity_scale": 0.9996,
            "portion_point_coverage": {"unassigned": 0, "overlap": 0},
            "sample_lap_count": 6,
            "weather_rainfall": 0,
        },
        {
            "gp": "Abu Dhabi",
            "label": "Abu Dhabi",
            "status": "rejected_geometry_mismatch",
            "track_point_count": 1110,
            "track_length_m": 5546.570,
            "geojson_reference_length_m": 5281.0,
            "geometry_length_difference_vs_geojson_pct": 5.029,
            "portion_sequence_start_index": 1089,
            "lap_start_index": 7,
            "circular_offset_points": 28,
            "alignment_rmse_m": 23.27,
            "similarity_scale": 1.0309,
            "portion_point_coverage": {"unassigned": 0, "overlap": 0},
            "sample_lap_count": 6,
            "weather_rainfall": 0,
            "rejection_reason": "Geometry length differs from GeoJSON by more than 5%; shape alignment residual exceeds 10 m.",
        },
    ],
    "category_speed_medians_kmh": {
        "COTA": {"slow": 132.058, "medium": 208.321, "fast": 215.016, "straight": 243.570},
        "Monza": {"slow": 120.497, "medium": 214.697, "fast": 251.543, "straight": 292.523},
    },
    "monza_speed_difference_pct_vs_cota": {
        "slow": -8.75,
        "medium": 3.06,
        "fast": 16.99,
        "straight": 20.10,
    },
    "conclusion": {
        "two_circuits_pass_alignment_gate": True,
        "one_circuit_rejected": True,
        "one_global_speed_per_category_is_sufficient": False,
        "per_circuit_telemetry_profiles_required": True,
        "production_calibration_ready": False,
        "production_coefficients_changed": False,
        "v132_speeds_replaced": False,
        "simulation_started": False,
    },
    "next_work": [
        "Align the remaining ten circuits with raw qualifying telemetry.",
        "Keep Abu Dhabi excluded until its TUMFTM/GeoJSON layout discrepancy is resolved.",
        "Compare circuit-specific category speed distributions and validate on held-out circuits.",
        "Do not replace V132 references until all alignment and cross-circuit quality gates pass.",
    ],
}


def build_multi_circuit_portion_alignment_audit_v136() -> dict[str, Any]:
    """Return read-only multi-circuit alignment results and fail-closed policy."""
    report = deepcopy(_REPORT)
    report.update({
        "audit_version": "V136",
        "scope": "multi_circuit_alignment_quality_audit_no_production_physics_changes",
    })
    return report


__all__ = ["build_multi_circuit_portion_alignment_audit_v136"]
