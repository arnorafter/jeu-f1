"""V144 — dense real GPS timing pilot for Australia (Albert Park).

Uses 150 original OpenF1 location records per selected dry qualifying lap.
Research only: production chronos, coefficients and game rules are untouched.
"""
from __future__ import annotations

import base64
import gzip
import json
import struct
import zlib
from pathlib import Path
from typing import Any

from V132.f1_detailed_portion_chrono_v132 import load_detailed_portion_geometry_v132
from V137.f1_gps_portion_alignment_v137 import align_gps_to_track_v137
from V138.f1_gps_sample_projection_v138 import project_gps_samples_to_portions_v138
from V140.f1_gps_portion_distance_timing_v140 import summarize_gps_portion_timing_by_distance_v140

ROOT = Path(__file__).resolve().parent.parent


def _load_payload() -> dict[str, Any]:
    encoded = "".join(
        (ROOT / "V144" / f"australia_dense_samples.part{i}.txt").read_text(encoding="ascii").strip()
        for i in (1, 2)
    )
    try:
        raw = gzip.decompress(base64.b64decode(encoded, validate=True))
    except (ValueError, OSError, zlib.error):
        # A one-character transfer overrun can occur when a long base64 block
        # is copied into the repository. Accept a repair only if gzip CRC and
        # JSON parsing both succeed; otherwise fail closed.
        if len(encoded) % 4 != 1:
            raise
        repaired = None
        for index in range(len(encoded)):
            candidate = encoded[:index] + encoded[index + 1:]
            try:
                candidate_raw = gzip.decompress(base64.b64decode(candidate, validate=True))
                parsed = json.loads(candidate_raw.decode("utf-8"))
                repaired = parsed
                break
            except (ValueError, OSError, zlib.error, UnicodeDecodeError, json.JSONDecodeError):
                continue
        if repaired is None:
            raise ValueError("V144 GPS payload integrity check failed")
        return repaired
    return json.loads(raw.decode("utf-8"))


def _decode_lap(lap: dict[str, Any]) -> tuple[list[tuple[float, float]], list[float]]:
    count = int(lap["location_sample_count"])
    raw = base64.b64decode(lap["gps_delta_int16_le_b64"])
    if len(raw) != (count - 1) * 6:
        raise ValueError("V144 malformed GPS delta payload")
    x, y, t = (int(value) for value in lap["origin_decimeter_ms"])
    points = [(x / 10.0, y / 10.0)]
    timestamps = [t / 1000.0]
    for dx, dy, dt in struct.iter_unpack("<hhh", raw):
        x += dx
        y += dy
        t += dt
        points.append((x / 10.0, y / 10.0))
        timestamps.append(t / 1000.0)
    if len(points) != count or any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("V144 decoded GPS samples have invalid count or time order")
    return points, timestamps


def build_australia_dense_gps_timing_pilot_v144() -> dict[str, Any]:
    payload = _load_payload()
    tracks = json.loads((ROOT / "V141" / "tumftm_track_centerlines_v141.json").read_text(encoding="utf-8"))
    geometry = load_detailed_portion_geometry_v132()
    track_record = next(row for row in tracks["tracks"] if row["file"] == payload["track_file"].removesuffix(".csv"))
    track_points = [tuple(point) for point in track_record["points"]]
    raw_portions = geometry["portions_by_gp"][payload["gp"]]
    portions = [
        {"start": row["point_start"], "end": row["point_end"],
         "category": row["segment"], "length_m": row["length_m"]}
        for row in raw_portions
    ]
    decoded = [_decode_lap(lap) for lap in payload["laps"]]
    alignment = align_gps_to_track_v137(track_points, decoded[0][0], sample_count=150)

    lap_results = []
    category_totals: dict[str, float] = {}
    for lap, (gps_points, timestamps) in zip(payload["laps"], decoded):
        projected = project_gps_samples_to_portions_v138(
            track_points=track_points, gps_points=gps_points,
            alignment=alignment, portions=portions,
        )
        timing = summarize_gps_portion_timing_by_distance_v140(
            projection_result=projected, timestamps=timestamps,
            track_points=track_points, portions=portions,
        )
        official = float(lap["lap_s"])
        scale = official / timing["elapsed_s"]
        lap_category_times: dict[str, float] = {}
        for row in timing["portions"]:
            category = str(portions[row["portion_index"]]["category"])
            value = float(row["elapsed_s"]) * scale
            lap_category_times[category] = lap_category_times.get(category, 0.0) + value
            category_totals[category] = category_totals.get(category, 0.0) + value
        lap_results.append({
            "driver_number": lap["driver_number"],
            "lap_number": lap["lap_number"],
            "official_lap_s": official,
            "gps_sample_count": len(gps_points),
            "car_data_sample_count": lap["car_data_sample_count"],
            "timed_elapsed_before_scale_s": timing["elapsed_s"],
            "time_scale_to_official_lap": scale,
            "allocated_elapsed_after_scale_s": sum(lap_category_times.values()),
            "time_conserved_to_official_lap": abs(sum(lap_category_times.values()) - official) < 1e-6,
            "mean_gps_projection_error_m": projected["mean_error_m"],
            "max_gps_projection_error_m": projected["max_error_m"],
            "portion_count_with_time": len(timing["portions"]),
            "distance_allocation_conserves_elapsed_time": timing["allocation_conserves_elapsed_time"],
            "category_time_s": lap_category_times,
        })

    lap_count = len(lap_results)
    mean_category_times = {key: value / lap_count for key, value in category_totals.items()}
    return {
        "pilot_version": "V144",
        "circuit": payload["circuit"],
        "method": payload["sample_method"],
        "track_point_count": len(track_points),
        "portion_count": len(portions),
        "alignment": {
            "rmse_m": alignment["rmse_m"],
            "scale": alignment["scale"],
            "direction": alignment["direction"],
            "mirrored": alignment["mirrored"],
            "offset_index": alignment["offset_index"],
            "sample_count": alignment["sample_count"],
        },
        "selected_lap_count": lap_count,
        "laps": lap_results,
        "mean_category_time_s": mean_category_times,
        "mean_category_time_total_s": sum(mean_category_times.values()),
        "conclusion": {
            "all_laps_reconcile_to_official_duration": all(x["time_conserved_to_official_lap"] for x in lap_results),
            "production_coefficients_changed": False,
            "v132_provisional_speeds_replaced": False,
            "game_rules_changed": False,
            "simulation_started": False,
            "next_step": "inspect dense Australia results and add brake/throttle exposure overlays before expanding to the next circuit.",
        },
    }


__all__ = ["build_australia_dense_gps_timing_pilot_v144"]
