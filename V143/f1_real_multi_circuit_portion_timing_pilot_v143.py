"""V143 — run the first real multi-circuit GPS-to-portion timing pilot.

Uses a compact, filtered sample of the six fastest dry qualifying laps from
Australia, Austin/COTA and Monza. Research only; production chronos are frozen.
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
from V140.f1_gps_portion_distance_timing_v140 import summarize_gps_portion_timing_by_distance_v140


ROOT = Path(__file__).resolve().parent.parent


def _load_sample_payload() -> dict[str, Any]:
    encoded = "".join(
        (ROOT / "V143" / f"telemetry_samples_2024.part{i}.txt").read_text(encoding="ascii").strip()
        for i in (1, 2)
    )
    return json.loads(gzip.decompress(base64.b64decode(encoded)).decode("utf-8"))


def _decode_lap(lap: dict[str, Any]) -> tuple[list[tuple[float, float]], list[float]]:
    count = int(lap["sample_count"])
    origin = lap["origin_decimeter_ms"]
    raw = base64.b64decode(lap["delta_int16_le_b64"])
    if len(raw) != (count - 1) * 6:
        raise ValueError("V143 malformed delta sample payload")
    x, y, t = (int(value) for value in origin)
    points = [(x / 10.0, y / 10.0)]
    timestamps = [t / 1000.0]
    for dx, dy, dt in struct.iter_unpack("<hhh", raw):
        x += dx
        y += dy
        t += dt
        points.append((x / 10.0, y / 10.0))
        timestamps.append(t / 1000.0)
    if len(points) != count or any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("V143 decoded lap has invalid sample count or time order")
    return points, timestamps


def build_real_multi_circuit_portion_timing_pilot_v143() -> dict[str, Any]:
    samples = _load_sample_payload()
    tracks = json.loads((ROOT / "V141" / "tumftm_track_centerlines_v141.json").read_text(encoding="utf-8"))
    geometry = load_detailed_portion_geometry_v132()
    results = []
    for circuit in samples["circuits"]:
        track_record = next(row for row in tracks["tracks"] if row["file"] == circuit["track_file"])
        track_points = [tuple(point) for point in track_record["points"]]
        raw_portions = geometry["portions_by_gp"][circuit["gp"]]
        portions = [
            {
                "start": row["point_start"],
                "end": row["point_end"],
                "category": row["segment"],
                "length_m": row["length_m"],
            }
            for row in raw_portions
        ]
        decoded = [_decode_lap(lap) for lap in circuit["laps"]]
        alignment = align_gps_to_track_v137(track_points, decoded[0][0], sample_count=75)
        lap_results = []
        category_times: dict[str, float] = {}
        for lap, (gps_points, timestamps) in zip(circuit["laps"], decoded):
            projected = project_gps_samples_to_portions_v138(
                track_points=track_points,
                gps_points=gps_points,
                alignment=alignment,
                portions=portions,
            )
            timing = summarize_gps_portion_timing_by_distance_v140(
                projection_result=projected,
                timestamps=timestamps,
                track_points=track_points,
                portions=portions,
            )
            scale = float(lap["lap_s"]) / timing["elapsed_s"]
            for row in timing["portions"]:
                category = str(portions[row["portion_index"]]["category"])
                category_times[category] = category_times.get(category, 0.0) + row["elapsed_s"] * scale
            lap_results.append({
                "driver_number": lap["driver_number"],
                "lap_number": lap["lap_number"],
                "official_lap_s": lap["lap_s"],
                "allocated_elapsed_s": timing["elapsed_s"],
                "time_scale_to_official_lap": scale,
                "mean_gps_projection_error_m": projected["mean_error_m"],
                "max_gps_projection_error_m": projected["max_error_m"],
                "portion_count_with_time": len(timing["portions"]),
                "time_conserved": timing["allocation_conserves_elapsed_time"],
            })
        total = sum(category_times.values())
        category_means = {key: value / len(circuit["laps"]) for key, value in category_times.items()}
        results.append({
            "circuit": circuit["circuit"],
            "gp": circuit["gp"],
            "track_point_count": len(track_points),
            "portion_count": len(portions),
            "alignment": {
                "rmse_m": alignment["rmse_m"],
                "scale": alignment["scale"],
                "direction": alignment["direction"],
                "mirrored": alignment["mirrored"],
                "offset_index": alignment["offset_index"],
            },
            "selected_lap_count": len(lap_results),
            "laps": lap_results,
            "mean_category_time_s": category_means,
            "mean_category_time_total_s": total / len(lap_results),
            "status": "real_telemetry_pilot_not_production",
        })
    return {
        "pilot_version": "V143",
        "scope": "three_circuit_real_qualifying_gps_to_portion_timing_pilot",
        "sample_method": samples["sample_method"],
        "circuits": results,
        "conclusion": {
            "circuits_processed": len(results),
            "selected_laps_processed": sum(row["selected_lap_count"] for row in results),
            "production_coefficients_changed": False,
            "v132_provisional_speeds_replaced": False,
            "simulation_started": False,
            "next_step": "extend the same validated pipeline to the other seven geometry-eligible raw telemetry circuits; retain Abu Dhabi, Imola and Zandvoort exclusions.",
        },
    }


__all__ = ["build_real_multi_circuit_portion_timing_pilot_v143"]
