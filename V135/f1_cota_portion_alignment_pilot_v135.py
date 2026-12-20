"""V135 — COTA GPS-to-portion alignment pilot, evidence only.

The pilot demonstrates the alignment method on one dry 2024 qualifying session.
Its measured category speeds are not production coefficients.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

_PILOT = {
    "source": {
        "telemetry_archive": "DONNEES_F1_COMPLETES_RESULTATS.zip",
        "session": "Austin 2024 qualifying (COTA)",
        "track_geometry": "TUMFTM/racetrack-database/tracks/Austin.csv",
        "track_geometry_commit": "e59595d1f3573b30d1ded6a08984935b957688e0",
        "track_geometry_license": "LGPL-3.0",
        "telemetry_channels": ["OpenF1 location x/y", "OpenF1 car_data speed", "OpenF1 laps", "OpenF1 weather"],
        "weather_rainfall": 0,
    },
    "alignment": {
        "track_point_count": 1102,
        "track_length_m": 5507.5,
        "gps_samples_used_for_shape_alignment": 100,
        "alignment_rmse_m": 6.7,
        "similarity_scale": 1.002,
        "rotation_rad": 0.0,
        "direction": "forward",
        "mirrored": False,
        "lap_start_track_point_index": 6,
        "v132_portion_sequence_start_point_index": 1080,
        "portion_sequence_start_to_lap_start_points": 28,
        "point_to_portion_coverage": 1102,
        "portion_sequence_wraps_across_start_finish": True,
    },
    "sample_laps": [
        {"driver_number": 4, "lap_s": 92.330},
        {"driver_number": 1, "lap_s": 92.361},
        {"driver_number": 55, "lap_s": 92.652},
        {"driver_number": 16, "lap_s": 92.740},
        {"driver_number": 81, "lap_s": 92.950},
        {"driver_number": 63, "lap_s": 92.974},
    ],
    "category_speed_medians_kmh": {
        "slow": 132.058,
        "medium": 208.321,
        "fast": 215.016,
        "straight": 243.570,
    },
    "v132_provisional_category_speeds_kmh": {
        "slow": 139.150,
        "medium": 220.000,
        "fast": 279.800,
        "straight": 319.400,
    },
    "category_speed_difference_pct_vs_v132": {
        "slow": -5.1,
        "medium": -5.3,
        "fast": -23.2,
        "straight": -23.7,
    },
    "normalised_category_times_s": {
        "base_anchor_s": 91.330,
        "measured_telemetry": {
            "slow": 14.465,
            "medium": 18.953,
            "fast": 12.676,
            "straight": 45.236,
        },
        "v132_provisional": {
            "slow": 16.516,
            "medium": 21.591,
            "fast": 11.720,
            "straight": 41.503,
        },
    },
    "method": {
        "lap_selection": "six fastest clean driver laps; all sample laps dry",
        "progress_mapping": "align location path to TUMFTM centreline; integrate car_data speed over location timestamps; map cumulative distance to the 1,102 source points and V132 portion ranges",
        "time_assignment": "location timestamp intervals assigned to the mapped portion category; unsampled start/end intervals retained",
        "category_speed": "median across the six lap-level category speeds",
        "normalisation": "category times rescaled to the approved perfect-car anchor: best 2024 qualifying lap minus 1.000 s",
    },
    "status": {
        "calibration_status": "single_circuit_pilot_only_not_production",
        "production_coefficients_changed": False,
        "v132_speeds_replaced": False,
        "simulation_started": False,
        "generalisation_validated": False,
    },
    "next_work": [
        "Repeat the geometric alignment and speed-integration process on the other 12 raw telemetry circuits.",
        "Check each circuit's track point count, alignment residual, start/finish offset and circular portion coverage.",
        "Compare lap-level and circuit-level distributions; reject poor alignments and wet/invalid laps.",
        "Validate category/radius response on held-out circuits before changing any V132 reference speed.",
    ],
}


def build_cota_portion_alignment_pilot_v135() -> dict[str, Any]:
    """Return the COTA pilot evidence without changing production physics."""
    report = deepcopy(_PILOT)
    report.update({
        "pilot_version": "V135",
        "scope": "one_circuit_gps_portion_alignment_evidence_only",
    })
    return report


__all__ = ["build_cota_portion_alignment_pilot_v135"]
