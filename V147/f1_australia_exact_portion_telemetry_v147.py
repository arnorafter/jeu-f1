"""V147 — Australia exact physical-portion brake/throttle allocation.

Uses every original Location and car_data sample from the six reference laps.
Each valid car_data interval is allocated exactly once across V132 portions;
intervals crossing physical boundaries are split by traveled distance.
Offline research only: production chronos, coefficients and rules are untouched.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from V132.f1_detailed_portion_chrono_v132 import load_detailed_portion_geometry_v132
from V137.f1_gps_portion_alignment_v137 import align_gps_to_track_v137
from V138.f1_gps_sample_projection_v138 import project_gps_samples_to_portions_v138
from V140.f1_gps_portion_distance_timing_v140 import summarize_gps_portion_timing_by_distance_v140
from V145.f1_australia_brake_throttle_overlay_v145 import _load_car_data
from V145.f1_brake_throttle_portion_analysis_v145 import (
    map_car_data_exposure_to_portions_v145,
    compare_six_pilot_portion_signatures_v145,
)
from V146.f1_australia_full_location_overlay_v146 import (
    _load_location_payload,
    _decode_location_lap,
)

ROOT = Path(__file__).resolve().parent.parent


def build_australia_exact_portion_telemetry_v147() -> dict[str, Any]:
    location_payload = _load_location_payload()
    car_payload = _load_car_data()
    if len(location_payload["laps"]) != 6 or len(car_payload["laps"]) != 6:
        raise ValueError("V147 requires exactly the six Australia reference laps")
    location_by_key = {(x["driver_number"], x["lap_number"]): x for x in location_payload["laps"]}
    car_by_key = {(x["driver_number"], x["lap_number"]): x for x in car_payload["laps"]}
    if set(location_by_key) != set(car_by_key):
        raise ValueError("V147 Location and car_data laps do not match")

    tracks = json.loads((ROOT / "V141" / "tumftm_track_centerlines_v141.json").read_text(encoding="utf-8"))
    geometry = load_detailed_portion_geometry_v132()
    track_record = next(row for row in tracks["tracks"] if row["file"] == "Melbourne")
    track_points = [tuple(point) for point in track_record["points"]]
    raw_portions = geometry["portions_by_gp"]["Australia"]
    portions = [
        {"start": row["point_start"], "end": row["point_end"],
         "category": row["segment"], "length_m": row["length_m"],
         "number": row["number"], "segment": row["segment"]}
        for row in raw_portions
    ]

    decoded = {key: _decode_location_lap(row) for key, row in location_by_key.items()}
    first_key = next(iter(location_by_key))
    alignment = align_gps_to_track_v137(track_points, decoded[first_key][0], sample_count=300)

    lap_results = []
    comparison_inputs = []
    category_totals: dict[str, dict[str, float]] = {}
    for key, location_lap in location_by_key.items():
        gps_points, gps_times = decoded[key]
        projection = project_gps_samples_to_portions_v138(
            track_points=track_points, gps_points=gps_points,
            alignment=alignment, portions=portions,
        )
        car_lap = car_by_key[key]
        car_samples = [
            {
                "driver_number": int(car_lap["driver_number"]),
                "timestamp_s": int(row[0]) / 1000.0,
                "speed": float(row[1]),
                "brake": float(row[2]),
                "throttle": float(row[3]),
            }
            for row in car_lap["samples"]
        ]
        exposure = map_car_data_exposure_to_portions_v145(
            track_points=track_points,
            gps_points=gps_points,
            gps_timestamps_s=gps_times,
            alignment=alignment,
            portions=portions,
            car_data_samples=car_samples,
            max_sample_gap_s=0.75,
        )
        timing = summarize_gps_portion_timing_by_distance_v140(
            projection_result=projection, timestamps=gps_times,
            track_points=track_points, portions=portions,
        )
        official = float(car_lap["official_lap_s"])
        scale = official / float(timing["elapsed_s"])
        portion_times = {
            str(int(row["portion_index"])): float(row["elapsed_s"]) * scale
            for row in timing["portions"]
        }
        enriched_portions = []
        for row in exposure["portions"]:
            index = int(row["portion_index"])
            enriched_portions.append({
                **row,
                "portion_number": int(portions[index]["number"]),
                "category": str(portions[index]["segment"]),
            })
            category = str(portions[index]["segment"])
            total = category_totals.setdefault(category, {
                "duration_s": 0.0, "brake_active_s": 0.0,
                "throttle_integral_pct_s": 0.0, "low_throttle_s": 0.0,
                "speed_integral_kmh_s": 0.0,
            })
            for metric in total:
                total[metric] += float(row[metric])

        lap_result = {
            "driver_number": int(car_lap["driver_number"]),
            "lap_number": int(car_lap["lap_number"]),
            "official_lap_s": official,
            "location_sample_count": len(gps_points),
            "source_location_sample_count": int(location_lap["sample_count"]),
            "car_data_sample_count": len(car_samples),
            "gps_mean_projection_error_m": float(projection["mean_error_m"]),
            "gps_max_projection_error_m": float(projection["max_error_m"]),
            "telemetry_coverage_s": float(exposure["elapsed_s"]),
            "telemetry_coverage_pct": 100.0 * float(exposure["elapsed_s"]) / official,
            "excluded_internal_gap_s": float(exposure["excluded_interval_s"]),
            "excluded_internal_gap_count": int(exposure["excluded_interval_count"]),
            "portion_times_s": portion_times,
            "exposure": {
                **exposure,
                "portions": enriched_portions,
            },
            "time_loss_comparison_coverage": len(set(portion_times) & {str(x["portion_index"]) for x in enriched_portions}),
        }
        lap_results.append(lap_result)
        comparison_inputs.append({
            "driver_number": int(car_lap["driver_number"]),
            "portion_times_s": portion_times,
            "exposures": {"portions": enriched_portions},
        })

    comparison = compare_six_pilot_portion_signatures_v145(comparison_inputs)
    precise_categories = {}
    for category, totals in category_totals.items():
        duration = totals["duration_s"]
        precise_categories[category] = {
            **totals,
            "brake_active_pct_of_time": 100.0 * totals["brake_active_s"] / duration if duration else 0.0,
            "mean_throttle_pct": totals["throttle_integral_pct_s"] / duration if duration else 0.0,
            "low_throttle_pct_of_time": 100.0 * totals["low_throttle_s"] / duration if duration else 0.0,
            "mean_speed_kmh": totals["speed_integral_kmh_s"] / duration if duration else 0.0,
        }

    return {
        "pilot_version": "V147",
        "circuit": "Australie — Albert Park",
        "method": "all original OpenF1 Location and car_data samples; 300-point alignment; time interpolation; physical interval splitting by traveled distance across V132 portions",
        "selected_lap_count": len(lap_results),
        "physical_portion_count": len(portions),
        "alignment": {
            "rmse_m": float(alignment["rmse_m"]),
            "sample_count": int(alignment["sample_count"]),
            "direction": alignment["direction"],
            "mirrored": bool(alignment["mirrored"]),
        },
        "laps": lap_results,
        "precise_mean_category_exposures_per_lap": precise_categories,
        "six_pilot_portion_comparison": comparison,
        "conclusion": {
            "all_original_location_samples_used": all(x["location_sample_count"] == x["source_location_sample_count"] for x in lap_results),
            "all_six_laps_have_time_conserved_exposures": all(x["exposure"]["time_conserved"] for x in lap_results),
            "no_physical_portion_double_counted": all(abs(x["exposure"]["allocated_elapsed_s"] - x["exposure"]["elapsed_s"]) < 1e-8 for x in lap_results),
            "all_six_pilots_compared_on_common_portions": comparison["driver_count"] == 6 and comparison["distinct_physical_portions_compared"] > 0,
            "exposure_times_added_to_lap_chrono": False,
            "production_coefficients_changed": False,
            "game_rules_changed": False,
            "simulation_started": False,
        },
        "interpretation": "The signature ranking is diagnostic association, not causal proof. Portion time gaps are observed GPS-derived differences; brake/throttle exposures describe driving inputs and are not added to lap times.",
    }


__all__ = ["build_australia_exact_portion_telemetry_v147"]
