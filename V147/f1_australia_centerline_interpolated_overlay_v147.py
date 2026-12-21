"""V147 — interpolate car_data timestamps along the projected track centerline.

V146 assigned each car_data interval to the nearest GPS sample. V147 instead
interpolates along-track progress between the two GPS positions bracketing each
car_data interval midpoint. Raw car_data channels are never interpolated.
"""
from __future__ import annotations

import bisect
import json
from pathlib import Path
from typing import Any

from V137.f1_gps_portion_alignment_v137 import align_gps_to_track_v137, build_point_to_portion_map_v137
from V138.f1_gps_sample_projection_v138 import project_gps_samples_to_portions_v138
from V145.f1_australia_brake_throttle_overlay_v145 import _integrate_lap, _load_car_data
from V146.f1_australia_full_location_overlay_v146 import _decode_location_lap, _load_location_payload
from V132.f1_detailed_portion_chrono_v132 import load_detailed_portion_geometry_v132

ROOT = Path(__file__).resolve().parent.parent


def _track_progress_positions(
    projection: dict[str, Any],
    track_points: list[tuple[float, float]],
    portions: list[dict[str, Any]],
) -> tuple[list[float], list[float], list[int], int]:
    point_map = build_point_to_portion_map_v137(len(track_points), portions)
    segment_lengths = [
        ((track_points[(i + 1) % len(track_points)][0] - point[0]) ** 2
         + (track_points[(i + 1) % len(track_points)][1] - point[1]) ** 2) ** 0.5
        for i, point in enumerate(track_points)
    ]
    cumulative = [0.0]
    for length in segment_lengths:
        if length <= 0:
            raise ValueError("V147 track contains a zero-length segment")
        cumulative.append(cumulative[-1] + length)
    track_length = cumulative[-1]
    direction = projection.get("track_direction", "forward")
    if direction == "forward":
        travel_lengths = segment_lengths
        travel_cumulative = cumulative
        travel_portions = [point_map[i] for i in range(len(track_points))]
    elif direction == "reverse":
        travel_lengths = [segment_lengths[(len(track_points) - 1 - i) % len(track_points)] for i in range(len(track_points))]
        travel_cumulative = [0.0]
        for length in travel_lengths:
            travel_cumulative.append(travel_cumulative[-1] + length)
        travel_portions = [point_map[(len(track_points) - 1 - i) % len(track_points)] for i in range(len(track_points))]
    else:
        raise ValueError("V147 unknown track direction")

    positions = []
    for row in projection["projections"]:
        segment = int(row["segment_index"])
        fraction = float(row["segment_fraction"])
        if direction == "forward":
            distance = travel_cumulative[segment] + fraction * travel_lengths[segment]
        else:
            reverse_segment = (len(track_points) - 1 - segment) % len(track_points)
            distance = travel_cumulative[reverse_segment] + (1.0 - fraction) * travel_lengths[reverse_segment]
        positions.append(distance)

    unwrapped = []
    clamped = 0
    for distance in positions:
        if not unwrapped:
            unwrapped.append(distance)
            continue
        previous = unwrapped[-1]
        candidate = distance
        if candidate < previous:
            if previous - candidate > track_length / 2.0:
                candidate += track_length
            else:
                candidate = previous
                clamped += 1
        if candidate - previous > 500.0:
            raise ValueError("V147 GPS progress jump exceeds 500 m; centerline interpolation is unsafe")
        unwrapped.append(candidate)

    return unwrapped, travel_cumulative, travel_portions, clamped


def _portion_at_time(
    target_s: float,
    gps_times: list[float],
    progress: list[float],
    travel_cumulative: list[float],
    travel_portions: list[int],
    track_length: float,
) -> int:
    index = bisect.bisect_right(gps_times, target_s) - 1
    if index < 0:
        distance = progress[0]
    elif index >= len(gps_times) - 1:
        distance = progress[-1]
    else:
        left_t, right_t = gps_times[index], gps_times[index + 1]
        fraction = (target_s - left_t) / (right_t - left_t)
        distance = progress[index] + fraction * (progress[index + 1] - progress[index])
    lap_distance = distance % track_length
    segment = bisect.bisect_right(travel_cumulative, lap_distance) - 1
    segment = max(0, min(segment, len(travel_portions) - 1))
    return travel_portions[segment]


def build_australia_centerline_interpolated_overlay_v147() -> dict[str, Any]:
    location_payload = _load_location_payload()
    car_payload = _load_car_data()
    locations = {(x["driver_number"], x["lap_number"]): x for x in location_payload["laps"]}
    cars = {(x["driver_number"], x["lap_number"]): x for x in car_payload["laps"]}
    if set(locations) != set(cars) or len(locations) != 6:
        raise ValueError("V147 requires the exact six matched Australia reference laps")

    tracks = json.loads((ROOT / "V141" / "tumftm_track_centerlines_v141.json").read_text(encoding="utf-8"))
    track_points = [tuple(point) for point in next(x for x in tracks["tracks"] if x["file"] == "Melbourne")["points"]]
    geometry = load_detailed_portion_geometry_v132()
    raw_portions = geometry["portions_by_gp"]["Australia"]
    portions = [
        {"start": row["point_start"], "end": row["point_end"], "category": row["segment"],
         "length_m": row["length_m"], "number": row["number"], "segment": row["segment"]}
        for row in raw_portions
    ]
    decoded = {key: _decode_location_lap(row) for key, row in locations.items()}
    first_key = next(iter(locations))
    alignment = align_gps_to_track_v137(track_points, decoded[first_key][0], sample_count=300)

    lap_results = []
    category_totals: dict[str, dict[str, float]] = {}
    for key, location_lap in locations.items():
        gps_points, gps_times = decoded[key]
        projection = project_gps_samples_to_portions_v138(
            track_points=track_points, gps_points=gps_points, alignment=alignment, portions=portions,
        )
        progress, travel_cumulative, travel_portions, clamped = _track_progress_positions(
            projection, track_points, portions,
        )
        track_length = travel_cumulative[-1]
        car_lap = cars[key]
        car_times = [int(row[0]) / 1000.0 for row in car_lap["samples"]]
        midpoint_times = [
            (left + right) / 2.0 for left, right in zip(car_times, car_times[1:])
            if 0 < right - left <= 0.75
        ]
        mapped_portions = [
            _portion_at_time(t, gps_times, progress, travel_cumulative, travel_portions, track_length)
            for t in midpoint_times
        ]
        result = _integrate_lap(car_lap, midpoint_times, mapped_portions, portions)
        result["location_sample_count"] = len(gps_points)
        result["gps_mean_projection_error_m"] = projection["mean_error_m"]
        result["gps_max_projection_error_m"] = projection["max_error_m"]
        result["centerline_progress_clamped_step_count"] = clamped
        result["centerline_interpolated_car_interval_count"] = len(mapped_portions)
        lap_results.append(result)
        for category, values in result["category_exposures"].items():
            total = category_totals.setdefault(category, {metric: 0.0 for metric in values})
            for metric, value in values.items():
                total[metric] += float(value)

    lap_count = len(lap_results)
    mean_categories = {}
    for category, totals in category_totals.items():
        mean = {metric: value / lap_count for metric, value in totals.items()}
        mean["mean_speed_kmh"] = totals["speed_time_integral_kmh_s"] / totals["elapsed_s"]
        mean_categories[category] = mean

    return {
        "pilot_version": "V147",
        "circuit": "Australie",
        "method": "interpolate projected along-centerline distance at each car_data interval midpoint; do not interpolate car_data channels",
        "selected_lap_count": lap_count,
        "alignment_rmse_m": alignment["rmse_m"],
        "laps": lap_results,
        "mean_category_exposures_per_lap": mean_categories,
        "mean_brake_active_s_per_lap": sum(x["brake_active_s"] for x in lap_results) / lap_count,
        "mean_full_throttle_s_per_lap": sum(x["full_throttle_s"] for x in lap_results) / lap_count,
        "mean_traction_proxy_s_per_lap": sum(x["traction_proxy_s"] for x in lap_results) / lap_count,
        "conclusion": {
            "all_six_laps_have_valid_exposure_bounds": all(x["exposures_within_telemetry_coverage"] for x in lap_results),
            "all_car_intervals_mapped_once": all(x["centerline_interpolated_car_interval_count"] == x["sample_interval_count"] for x in lap_results),
            "braking_and_traction_are_overlays_not_extra_track_portions": True,
            "exposure_times_added_to_lap_chrono": False,
            "production_coefficients_changed": False,
            "v132_provisional_speeds_replaced": False,
            "game_rules_changed": False,
            "simulation_started": False,
        },
    }


__all__ = ["build_australia_centerline_interpolated_overlay_v147"]
