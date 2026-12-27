"""V145 — Australia braking/throttle overlays from original OpenF1 car_data.

Research only. Brake and traction are superimposed exposures, not extra
physical track portions and never added to the lap-time sum.
"""
from __future__ import annotations

import base64
import bisect
import gzip
import json
import math
from pathlib import Path
from typing import Any

from V132.f1_detailed_portion_chrono_v132 import load_detailed_portion_geometry_v132
from V138.f1_gps_sample_projection_v138 import project_gps_samples_to_portions_v138
from V140.f1_gps_portion_distance_timing_v140 import summarize_gps_portion_timing_by_distance_v140
from V144.f1_australia_dense_gps_timing_pilot_v144 import _decode_lap, _load_payload
from V145.f1_brake_throttle_portion_analysis_v145 import (
    map_car_data_exposure_to_portions_v145,
    compare_six_pilot_portion_signatures_v145,
)

ROOT = Path(__file__).resolve().parent.parent


def _load_car_data() -> dict[str, Any]:
    encoded = "".join(
        (ROOT / "V145" / f"australia_car_data.part{i}.txt").read_text(encoding="ascii").strip()
        for i in range(1, 5)
    )
    return json.loads(gzip.decompress(base64.b64decode(encoded, validate=True)).decode("utf-8"))


def _nearest_index(times: list[float], target: float) -> int:
    index = bisect.bisect_left(times, target)
    if index <= 0:
        return 0
    if index >= len(times):
        return len(times) - 1
    return index - 1 if target - times[index - 1] <= times[index] - target else index


def _empty_exposure() -> dict[str, float]:
    return {
        "brake_active_s": 0.0,
        "brake_input_equivalent_s": 0.0,
        "full_throttle_s": 0.0,
        "traction_proxy_s": 0.0,
        "throttle_input_equivalent_s": 0.0,
        "speed_time_integral_kmh_s": 0.0,
        "sample_interval_count": 0.0,
        "elapsed_s": 0.0,
    }


def _integrate_lap(
    lap: dict[str, Any],
    gps_timestamps: list[float],
    gps_portions: list[int],
    portions: list[dict[str, Any]],
) -> dict[str, Any]:
    samples = lap["samples"]
    if len(samples) < 2:
        raise ValueError("V145 requires at least two car_data samples per lap")
    car_times = [int(row[0]) / 1000.0 for row in samples]
    if any(b <= a for a, b in zip(car_times, car_times[1:])):
        raise ValueError("V145 car_data timestamps must be strictly increasing")
    if car_times[0] < -0.05 or car_times[-1] > float(lap["official_lap_s"]) + 0.05:
        raise ValueError("V145 car_data samples fall outside the selected lap")

    per_portion: dict[int, dict[str, float]] = {}
    per_category: dict[str, dict[str, float]] = {}
    brake_events = 0
    previous_braking = bool(int(samples[0][2]) > 0)
    max_gap = 0.0
    excluded_gap_s = 0.0
    excluded_gap_count = 0
    integrated_coverage_s = 0.0
    for i, (left, right) in enumerate(zip(samples, samples[1:])):
        t0, speed0, brake0, throttle0, _gear0 = left
        t1, speed1, brake1, throttle1, _gear1 = right
        dt = (int(t1) - int(t0)) / 1000.0
        if dt <= 0:
            raise ValueError(f"V145 non-positive car_data interval: {dt:.3f}s")
        max_gap = max(max_gap, dt)
        braking0, braking1 = int(brake0) > 0, int(brake1) > 0
        if dt > 0.75:
            # Do not interpolate control inputs across a long telemetry dropout.
            excluded_gap_s += dt
            excluded_gap_count += 1
            previous_braking = braking1
            continue
        midpoint = (int(t0) + int(t1)) / 2000.0
        gps_index = _nearest_index(gps_timestamps, midpoint)
        portion_index = gps_portions[gps_index]
        category = str(portions[portion_index]["segment"])

        if not braking0 and braking1:
            brake_events += 1
        previous_braking = braking1
        integrated_coverage_s += dt

        # Trapezoidal integration of the original 0–100 telemetry channels.
        exposure = per_portion.setdefault(portion_index, _empty_exposure())
        category_exposure = per_category.setdefault(category, _empty_exposure())
        values = {
            "brake_active_s": dt * (float(braking0) + float(braking1)) / 2.0,
            "brake_input_equivalent_s": dt * (int(brake0) + int(brake1)) / 200.0,
            "full_throttle_s": dt * (float(int(throttle0) >= 95) + float(int(throttle1) >= 95)) / 2.0,
            "traction_proxy_s": dt * (
                float(int(throttle0) >= 95 and int(speed0) < 200)
                + float(int(throttle1) >= 95 and int(speed1) < 200)
            ) / 2.0,
            "throttle_input_equivalent_s": dt * (int(throttle0) + int(throttle1)) / 200.0,
            "speed_time_integral_kmh_s": dt * (int(speed0) + int(speed1)) / 2.0,
            "sample_interval_count": 1.0,
            "elapsed_s": dt,
        }
        for key, value in values.items():
            exposure[key] += value
            category_exposure[key] += value

    first_s, last_s = car_times[0], car_times[-1]
    official = float(lap["official_lap_s"])
    telemetry_span = last_s - first_s
    coverage = integrated_coverage_s
    category_result = {}
    for category, values in per_category.items():
        category_result[category] = {
            **values,
            "mean_speed_kmh": values["speed_time_integral_kmh_s"] / values["elapsed_s"] if values["elapsed_s"] else 0.0,
            "brake_active_pct_of_category_time": 100.0 * values["brake_active_s"] / values["elapsed_s"] if values["elapsed_s"] else 0.0,
            "full_throttle_pct_of_category_time": 100.0 * values["full_throttle_s"] / values["elapsed_s"] if values["elapsed_s"] else 0.0,
        }
    portion_result = [
        {
            "portion_number": int(portions[index]["number"]),
            "category": str(portions[index]["segment"]),
            **values,
        }
        for index, values in sorted(per_portion.items())
    ]
    total_brake = sum(x["brake_active_s"] for x in per_category.values())
    total_full = sum(x["full_throttle_s"] for x in per_category.values())
    total_traction = sum(x["traction_proxy_s"] for x in per_category.values())
    return {
        "driver_number": lap["driver_number"],
        "lap_number": lap["lap_number"],
        "official_lap_s": official,
        "car_data_sample_count": len(samples),
        "telemetry_coverage_s": coverage,
        "telemetry_coverage_pct": 100.0 * coverage / official,
        "telemetry_span_s": telemetry_span,
        "start_gap_s": first_s,
        "end_gap_s": official - last_s,
        "excluded_internal_gap_s": excluded_gap_s,
        "excluded_internal_gap_count": excluded_gap_count,
        "max_car_data_sample_gap_s": max_gap,
        "brake_event_count": brake_events,
        "brake_active_s": total_brake,
        "full_throttle_s": total_full,
        "traction_proxy_s": total_traction,
        "category_exposures": category_result,
        "portion_exposures": portion_result,
        "exposures_within_telemetry_coverage": (
            0 <= total_brake <= coverage + 1e-8
            and 0 <= total_full <= coverage + 1e-8
            and 0 <= total_traction <= total_full + 1e-8
        ),
    }


def build_australia_brake_throttle_overlay_v145() -> dict[str, Any]:
    gps_payload = _load_payload()
    car_payload = _load_car_data()
    if len(gps_payload["laps"]) != 6 or len(car_payload["laps"]) != 6:
        raise ValueError("V145 requires exactly the six V144 Australia reference laps")
    gps_by_key = {(x["driver_number"], x["lap_number"]): x for x in gps_payload["laps"]}
    car_by_key = {(x["driver_number"], x["lap_number"]): x for x in car_payload["laps"]}
    if set(gps_by_key) != set(car_by_key):
        raise ValueError("V145 car_data laps do not match the V144 GPS reference laps")

    tracks = json.loads((ROOT / "V141" / "tumftm_track_centerlines_v141.json").read_text(encoding="utf-8"))
    geometry = load_detailed_portion_geometry_v132()
    track_record = next(row for row in tracks["tracks"] if row["file"] == gps_payload["track_file"].removesuffix(".csv"))
    track_points = [tuple(point) for point in track_record["points"]]
    raw_portions = geometry["portions_by_gp"][gps_payload["gp"]]
    portions = [
        {"start": row["point_start"], "end": row["point_end"], "category": row["segment"],
         "length_m": row["length_m"], "number": row["number"], "segment": row["segment"]}
        for row in raw_portions
    ]

    decoded = {key: _decode_lap(row) for key, row in gps_by_key.items()}
    first_key = next(iter(gps_by_key))
    from V137.f1_gps_portion_alignment_v137 import align_gps_to_track_v137
    alignment = align_gps_to_track_v137(track_points, decoded[first_key][0], sample_count=150)

    lap_results = []
    comparison_inputs = []
    category_totals: dict[str, dict[str, float]] = {}
    precise_category_totals: dict[str, dict[str, float]] = {}
    for key, car_lap in car_by_key.items():
        _gps_points, gps_times = decoded[key]
        gps_projection = project_gps_samples_to_portions_v138(
            track_points=track_points, gps_points=_gps_points, alignment=alignment, portions=portions,
        )
        result = _integrate_lap(
            car_lap, gps_times, gps_projection["portion_indices"], portions,
        )
        raw_samples = [
            {
                "driver_number": int(car_lap["driver_number"]),
                "timestamp_s": int(row[0]) / 1000.0,
                "speed": float(row[1]),
                "brake": float(row[2]),
                "throttle": float(row[3]),
            }
            for row in car_lap["samples"]
        ]
        precise_exposure = map_car_data_exposure_to_portions_v145(
            track_points=track_points,
            gps_points=_gps_points,
            gps_timestamps_s=gps_times,
            alignment=alignment,
            portions=portions,
            car_data_samples=raw_samples,
            max_sample_gap_s=0.75,
        )
        timing = summarize_gps_portion_timing_by_distance_v140(
            projection_result=gps_projection,
            timestamps=gps_times,
            track_points=track_points,
            portions=portions,
        )
        time_scale = float(car_lap["official_lap_s"]) / float(timing["elapsed_s"])
        portion_times = {
            str(int(row["portion_index"])): float(row["elapsed_s"]) * time_scale
            for row in timing["portions"]
        }
        result["gps_mean_projection_error_m"] = gps_projection["mean_error_m"]
        result["precise_portion_exposures"] = precise_exposure
        result["portion_times_s"] = portion_times
        result["telemetry_coverage_s"] = precise_exposure["elapsed_s"]
        result["telemetry_coverage_pct"] = 100.0 * precise_exposure["elapsed_s"] / float(car_lap["official_lap_s"])
        result["excluded_internal_gap_s"] = precise_exposure["excluded_interval_s"]
        result["excluded_internal_gap_count"] = precise_exposure["excluded_interval_count"]
        result["excluded_gps_gap_interval_s"] = precise_exposure["excluded_gps_gap_interval_s"]
        result["excluded_gps_gap_interval_count"] = precise_exposure["excluded_gps_gap_interval_count"]
        result["coverage_status"] = (
            "eligible_for_research" if result["telemetry_coverage_pct"] >= 94.0
            else "insufficient_for_calibration"
        )
        lap_results.append(result)
        comparison_inputs.append({
            "driver_number": int(car_lap["driver_number"]),
            "portion_times_s": portion_times,
            "exposures": precise_exposure,
        })
        for portion_row in precise_exposure["portions"]:
            category = str(portions[int(portion_row["portion_index"])]["segment"])
            total = precise_category_totals.setdefault(category, {
                "duration_s": 0.0, "brake_active_s": 0.0,
                "throttle_integral_pct_s": 0.0, "low_throttle_s": 0.0,
                "speed_integral_kmh_s": 0.0,
            })
            for metric in total:
                total[metric] += float(portion_row[metric])
        for category, values in result["category_exposures"].items():
            total = category_totals.setdefault(category, _empty_exposure())
            for metric, value in values.items():
                if metric in total:
                    total[metric] += float(value)

    lap_count = len(lap_results)
    mean_categories = {}
    for category, totals in category_totals.items():
        mean = {key: value / lap_count for key, value in totals.items()}
        mean["mean_speed_kmh"] = (
            totals["speed_time_integral_kmh_s"] / totals["elapsed_s"]
        )
        mean_categories[category] = mean
    precise_mean_categories = {}
    for category, totals in precise_category_totals.items():
        duration = totals["duration_s"]
        precise_mean_categories[category] = {
            **totals,
            "mean_brake_fraction": totals["brake_active_s"] / duration if duration else 0.0,
            "mean_throttle_pct": totals["throttle_integral_pct_s"] / duration if duration else 0.0,
            "low_throttle_fraction": totals["low_throttle_s"] / duration if duration else 0.0,
            "mean_speed_kmh": totals["speed_integral_kmh_s"] / duration if duration else 0.0,
        }
    portion_comparison = compare_six_pilot_portion_signatures_v145(comparison_inputs)

    return {
        "pilot_version": "V145",
        "circuit": "Australie",
        "source": car_payload["source"],
        "method": "original OpenF1 car_data samples, trapezoidal exposure integration, timestamp alignment to V144 GPS projections",
        "selected_lap_count": lap_count,
        "alignment_rmse_m": alignment["rmse_m"],
        "laps": lap_results,
        "mean_category_exposures_per_lap": mean_categories,
        "precise_mean_category_exposures_per_lap": precise_mean_categories,
        "six_pilot_portion_comparison": portion_comparison,
        "mean_brake_active_s_per_lap": sum(x["brake_active_s"] for x in lap_results) / lap_count,
        "mean_full_throttle_s_per_lap": sum(x["full_throttle_s"] for x in lap_results) / lap_count,
        "mean_traction_proxy_s_per_lap": sum(x["traction_proxy_s"] for x in lap_results) / lap_count,
        "conclusion": {
            "all_six_laps_have_valid_exposure_bounds": all(x["exposures_within_telemetry_coverage"] for x in lap_results),
            "all_six_laps_meet_v181_coverage_gate": all(x["telemetry_coverage_pct"] >= 94.0 for x in lap_results),
            "all_six_laps_have_conserved_physical_portion_exposure_time": all(x["precise_portion_exposures"]["time_conserved"] for x in lap_results),
            "braking_and_traction_are_overlays_not_extra_track_portions": True,
            "exposure_times_added_to_lap_chrono": False,
            "production_coefficients_changed": False,
            "v132_provisional_speeds_replaced": False,
            "game_rules_changed": False,
            "simulation_started": False,
        },
    }


__all__ = ["build_australia_brake_throttle_overlay_v145"]
