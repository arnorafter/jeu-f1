"""V146 — Australia full-resolution original GPS + car_data overlay.

Uses every original OpenF1 location record from the six V144 reference laps,
rather than the 150-point V144 subset. Brake/throttle remain overlays.
"""
from __future__ import annotations

import base64
import gzip
import json
import struct
from pathlib import Path
from typing import Any

from V132.f1_detailed_portion_chrono_v132 import load_detailed_portion_geometry_v132
from V137.f1_gps_portion_alignment_v137 import align_gps_to_track_v137
from V138.f1_gps_sample_projection_v138 import project_gps_samples_to_portions_v138
from V145.f1_australia_brake_throttle_overlay_v145 import _integrate_lap, _load_car_data

ROOT = Path(__file__).resolve().parent.parent


def _load_location_payload() -> dict[str, Any]:
    encoded = "".join(
        (ROOT / "V146" / f"australia_location.part{i}.txt").read_text(encoding="ascii").strip()
        for i in range(1, 7)
    )
    return json.loads(gzip.decompress(base64.b64decode(encoded, validate=True)).decode("utf-8"))


def _decode_location_lap(lap: dict[str, Any]) -> tuple[list[tuple[float, float]], list[float]]:
    count = int(lap["sample_count"])
    raw = base64.b64decode(lap["delta_int16_le_b64"], validate=True)
    if len(raw) != (count - 1) * 6:
        raise ValueError("V146 malformed location delta payload")
    t, x, y = (int(value) for value in lap["origin_ms_dm"])
    points = [(x / 10.0, y / 10.0)]
    timestamps = [t / 1000.0]
    for dt, dx, dy in struct.iter_unpack("<hhh", raw):
        t += dt
        x += dx
        y += dy
        points.append((x / 10.0, y / 10.0))
        timestamps.append(t / 1000.0)
    if len(points) != count or any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("V146 decoded location samples have invalid count or time order")
    return points, timestamps


def build_australia_full_location_overlay_v146() -> dict[str, Any]:
    location_payload = _load_location_payload()
    car_payload = _load_car_data()
    if len(location_payload["laps"]) != 6 or len(car_payload["laps"]) != 6:
        raise ValueError("V146 requires exactly the six V144 Australia reference laps")
    location_by_key = {(x["driver_number"], x["lap_number"]): x for x in location_payload["laps"]}
    car_by_key = {(x["driver_number"], x["lap_number"]): x for x in car_payload["laps"]}
    if set(location_by_key) != set(car_by_key):
        raise ValueError("V146 location and car_data laps do not match")

    tracks = json.loads((ROOT / "V141" / "tumftm_track_centerlines_v141.json").read_text(encoding="utf-8"))
    geometry = load_detailed_portion_geometry_v132()
    track_record = next(row for row in tracks["tracks"] if row["file"] == "Melbourne")
    track_points = [tuple(point) for point in track_record["points"]]
    raw_portions = geometry["portions_by_gp"]["Australia"]
    portions = [
        {"start": row["point_start"], "end": row["point_end"], "category": row["segment"],
         "length_m": row["length_m"], "number": row["number"], "segment": row["segment"]}
        for row in raw_portions
    ]

    decoded = {key: _decode_location_lap(row) for key, row in location_by_key.items()}
    first_key = next(iter(location_by_key))
    alignment = align_gps_to_track_v137(track_points, decoded[first_key][0], sample_count=300)

    lap_results = []
    category_totals: dict[str, dict[str, float]] = {}
    for key, location_lap in location_by_key.items():
        gps_points, gps_times = decoded[key]
        projection = project_gps_samples_to_portions_v138(
            track_points=track_points, gps_points=gps_points,
            alignment=alignment, portions=portions,
        )
        result = _integrate_lap(
            car_by_key[key], gps_times, projection["portion_indices"], portions,
        )
        result["location_sample_count"] = len(gps_points)
        result["source_location_sample_count"] = int(location_lap["sample_count"])
        result["gps_mean_projection_error_m"] = projection["mean_error_m"]
        result["gps_max_projection_error_m"] = projection["max_error_m"]
        lap_results.append(result)
        for category, values in result["category_exposures"].items():
            total = category_totals.setdefault(category, {
                key: 0.0 for key in values
            })
            for metric, value in values.items():
                total[metric] += float(value)

    lap_count = len(lap_results)
    mean_categories = {}
    for category, totals in category_totals.items():
        mean = {key: value / lap_count for key, value in totals.items()}
        mean["mean_speed_kmh"] = (
            totals["speed_time_integral_kmh_s"] / totals["elapsed_s"]
            if totals["elapsed_s"] else 0.0
        )
        mean_categories[category] = mean

    return {
        "pilot_version": "V146",
        "circuit": "Australie",
        "method": "all original OpenF1 location and car_data records; 300-point alignment; nearest-time GPS-to-portion assignment",
        "selected_lap_count": lap_count,
        "alignment": {
            "rmse_m": alignment["rmse_m"],
            "scale": alignment["scale"],
            "direction": alignment["direction"],
            "mirrored": alignment["mirrored"],
            "offset_index": alignment["offset_index"],
            "sample_count": alignment["sample_count"],
        },
        "laps": lap_results,
        "mean_category_exposures_per_lap": mean_categories,
        "mean_brake_active_s_per_lap": sum(x["brake_active_s"] for x in lap_results) / lap_count,
        "mean_full_throttle_s_per_lap": sum(x["full_throttle_s"] for x in lap_results) / lap_count,
        "mean_traction_proxy_s_per_lap": sum(x["traction_proxy_s"] for x in lap_results) / lap_count,
        "conclusion": {
            "all_six_laps_have_valid_exposure_bounds": all(x["exposures_within_telemetry_coverage"] for x in lap_results),
            "all_original_location_samples_used": all(x["location_sample_count"] == x["source_location_sample_count"] for x in lap_results),
            "braking_and_traction_are_overlays_not_extra_track_portions": True,
            "exposure_times_added_to_lap_chrono": False,
            "production_coefficients_changed": False,
            "v132_provisional_speeds_replaced": False,
            "game_rules_changed": False,
            "simulation_started": False,
        },
    }


__all__ = ["build_australia_full_location_overlay_v146"]
