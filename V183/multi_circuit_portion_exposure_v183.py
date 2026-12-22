from __future__ import annotations

import argparse
import csv
import gzip
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from V132.f1_detailed_portion_chrono_v132 import load_detailed_portion_geometry_v132
from V137.f1_gps_portion_alignment_v137 import align_gps_to_track_v137
from V138.f1_gps_sample_projection_v138 import project_gps_samples_to_portions_v138
from V140.f1_gps_portion_distance_timing_v140 import summarize_gps_portion_timing_by_distance_v140
from V145.f1_brake_throttle_portion_analysis_v145 import (
    map_car_data_exposure_to_portions_v145,
    compare_six_pilot_portion_signatures_v145,
)

ROOT = Path(__file__).resolve().parent.parent

# raw folder, V141 centreline file, V132 official GP geometry key
CIRCUITS = {
    "Australia": ("australia", "Melbourne", "Australia"),
    "Austria": ("austria", "Spielberg", "Autriche"),
    "Barcelona": ("barcelona", "Catalunya", "Espagne"),
    "Brazil": ("brazil", "SaoPaulo", "Brazil"),
    "Canada": ("canada", "Montreal", "Canada"),
    "China": ("china", "Shanghai", "Chine"),
    "Japan": ("japan", "Suzuka", "Japon"),
    "Mexico": ("mexico", "MexicoCity", "Mexico"),
    "Austin": ("austin", "Austin", "États-Unis"),
}


def to_timestamp(value: str) -> float:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()


def read_location(path: Path) -> tuple[list[tuple[float, float]], list[float]]:
    points, timestamps = [], []
    with gzip.open(path, "rt", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            points.append((float(row["x"]) / 10.0, float(row["y"]) / 10.0))
            timestamps.append(to_timestamp(row["date"]))
    if len(points) < 100 or any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError(f"Invalid GPS stream: {path}")
    return points, timestamps


def read_car_data(path: Path, driver_number: int) -> tuple[list[dict[str, float | int]], int, int]:
    samples = []
    raw_count = 0
    invalid_count = 0
    with gzip.open(path, "rt", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            raw_count += 1
            speed, brake, throttle = float(row["speed"]), float(row["brake"]), float(row["throttle"])
            if speed < 0 or not (0 <= brake <= 100) or not (0 <= throttle <= 100):
                invalid_count += 1
                continue
            samples.append({
                "driver_number": driver_number,
                "timestamp_s": to_timestamp(row["date"]),
                "speed": speed,
                "brake": brake,
                "throttle": throttle,
            })
    if len(samples) < 100 or any(b["timestamp_s"] <= a["timestamp_s"] for a, b in zip(samples, samples[1:])):
        raise ValueError(f"Invalid car_data stream after excluding out-of-range sensor rows: {path}")
    return samples, raw_count, invalid_count


def build_portions(raw_portions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "start": int(row["point_start"]),
            "end": int(row["point_end"]),
            "category": str(row["segment"]),
            "length_m": float(row["length_m"]),
            "number": int(row["number"]),
            "segment": str(row["segment"]),
        }
        for row in raw_portions
    ]


def build_circuit(
    circuit_name: str,
    raw_root: Path,
    inventory: dict[str, Any],
    tracks: dict[str, Any],
    geometry: dict[str, Any],
) -> dict[str, Any]:
    raw_slug, track_file, geometry_key = CIRCUITS[circuit_name]
    track_record = next(row for row in tracks["tracks"] if row["file"] == track_file)
    track_points = [tuple(point) for point in track_record["points"]]
    geometry_candidates = [geometry_key]
    if circuit_name == "Austin":
        geometry_candidates += ["États-Unis", "USA", "United States", "United States (COTA)"]
    resolved_key = next((key for key in geometry_candidates if key in geometry["portions_by_gp"]), None)
    if resolved_key is None:
        raise KeyError(f"{circuit_name}: geometry key {geometry_key!r} not found; available={list(geometry['portions_by_gp'])}")
    portions = build_portions(geometry["portions_by_gp"][resolved_key])

    inventory_row = next(row for row in inventory["circuits"] if row["circuit"] == circuit_name)
    selected = inventory_row["selected_laps"]
    if len(selected) != 6 or len({int(x["driver_number_2024_sample"]) for x in selected}) != 6:
        raise ValueError(f"{circuit_name}: expected six distinct selected drivers")

    decoded: dict[tuple[int, int], tuple[list[tuple[float, float]], list[float]]] = {}
    raw_laps: dict[tuple[int, int], dict[str, Any]] = {}
    for selected_lap in selected:
        driver = int(selected_lap["driver_number_2024_sample"])
        lap_number = int(selected_lap["lap_number"])
        key = (driver, lap_number)
        lap_dir = raw_root / raw_slug / f"driver_{driver}_lap_{lap_number}"
        gps_points, gps_times = read_location(lap_dir / "location.csv.gz")
        car_samples, raw_car_count, invalid_car_count = read_car_data(lap_dir / "car_data.csv.gz", driver)
        if len(gps_points) != int(selected_lap["location_samples"]):
            raise ValueError(f"{circuit_name} {key}: GPS sample count differs from inventory")
        if raw_car_count != int(selected_lap["car_data_samples"]):
            raise ValueError(f"{circuit_name} {key}: raw car_data sample count differs from inventory")
        decoded[key] = (gps_points, gps_times)
        raw_laps[key] = {
            "samples": car_samples,
            "raw_count": raw_car_count,
            "invalid_count": invalid_car_count,
        }

    first_key = next(iter(decoded))
    alignment = align_gps_to_track_v137(track_points, decoded[first_key][0], sample_count=300)

    lap_results = []
    comparison_inputs = []
    category_totals: dict[str, dict[str, float]] = {}
    for selected_lap in selected:
        driver = int(selected_lap["driver_number_2024_sample"])
        lap_number = int(selected_lap["lap_number"])
        key = (driver, lap_number)
        gps_points, gps_times = decoded[key]
        car_data_record = raw_laps[key]
        car_samples = car_data_record["samples"]

        projection = project_gps_samples_to_portions_v138(
            track_points=track_points,
            gps_points=gps_points,
            alignment=alignment,
            portions=portions,
        )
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
            projection_result=projection,
            timestamps=gps_times,
            track_points=track_points,
            portions=portions,
        )
        official = float(selected_lap["lap_duration_s"])
        scale = official / float(timing["elapsed_s"])
        portion_times = {
            str(int(row["portion_index"])): float(row["elapsed_s"]) * scale
            for row in timing["portions"]
        }

        enriched_portions = []
        for row in exposure["portions"]:
            index = int(row["portion_index"])
            category = str(portions[index]["segment"])
            enriched = {
                **row,
                "portion_number": int(portions[index]["number"]),
                "category": category,
            }
            enriched_portions.append(enriched)
            total = category_totals.setdefault(category, {
                "duration_s": 0.0,
                "brake_active_s": 0.0,
                "throttle_integral_pct_s": 0.0,
                "low_throttle_s": 0.0,
                "speed_integral_kmh_s": 0.0,
            })
            for metric in total:
                total[metric] += float(row[metric])

        lap_results.append({
            "driver_number_2024_reference": driver,
            "lap_number": lap_number,
            "official_lap_s": official,
            "location_sample_count": len(gps_points),
            "car_data_sample_count": int(car_data_record["raw_count"]),
            "car_data_valid_sample_count": len(car_samples),
            "invalid_car_data_samples_excluded": int(car_data_record["invalid_count"]),
            "gps_mean_projection_error_m": float(projection["mean_error_m"]),
            "gps_max_projection_error_m": float(projection["max_error_m"]),
            "telemetry_coverage_s": float(exposure["elapsed_s"]),
            "telemetry_coverage_pct_of_official_lap": 100.0 * float(exposure["elapsed_s"]) / official,
            "excluded_internal_gap_s": float(exposure["excluded_interval_s"]),
            "excluded_internal_gap_count": int(exposure["excluded_interval_count"]),
            "allocated_elapsed_s": float(exposure["allocated_elapsed_s"]),
            "time_conserved": bool(exposure["time_conserved"]),
            "portion_times_s": portion_times,
            "exposure": {
                **exposure,
                "portions": enriched_portions,
            },
            "time_loss_comparison_coverage": len(
                set(portion_times) & {str(x["portion_index"]) for x in enriched_portions}
            ),
        })
        comparison_inputs.append({
            "driver_number": driver,
            "portion_times_s": portion_times,
            "exposures": {"portions": enriched_portions},
        })

    comparison = compare_six_pilot_portion_signatures_v145(comparison_inputs)
    category_summary = {}
    for category, totals in category_totals.items():
        duration = totals["duration_s"]
        category_summary[category] = {
            **totals,
            "brake_active_pct_of_time": 100.0 * totals["brake_active_s"] / duration if duration else 0.0,
            "mean_throttle_pct": totals["throttle_integral_pct_s"] / duration if duration else 0.0,
            "low_throttle_pct_of_time": 100.0 * totals["low_throttle_s"] / duration if duration else 0.0,
            "mean_speed_kmh": totals["speed_integral_kmh_s"] / duration if duration else 0.0,
        }

    return {
        "circuit": circuit_name,
        "raw_slug": raw_slug,
        "track_file": track_file,
        "geometry_key": resolved_key,
        "selected_lap_count": len(lap_results),
        "physical_portion_count": len(portions),
        "alignment": {
            "rmse_m": float(alignment["rmse_m"]),
            "sample_count": int(alignment["sample_count"]),
            "direction": alignment["direction"],
            "mirrored": bool(alignment["mirrored"]),
            "scale": float(alignment["scale"]),
        },
        "laps": lap_results,
        "category_exposure_totals_six_laps": category_summary,
        "six_reference_driver_portion_comparison": comparison,
        "conclusion": {
            "all_six_laps_have_time_conserved_exposures": all(x["time_conserved"] for x in lap_results),
            "invalid_car_data_samples_excluded": sum(x["invalid_car_data_samples_excluded"] for x in lap_results),
            "no_physical_portion_double_counted": all(
                abs(x["allocated_elapsed_s"] - x["telemetry_coverage_s"]) < 1e-8 for x in lap_results
            ),
            "all_six_reference_drivers_compared_on_common_portions": (
                comparison["driver_count"] == 6 and comparison["distinct_physical_portions_compared"] > 0
            ),
            "exposure_times_added_to_lap_chrono": False,
            "production_coefficients_changed": False,
            "game_rules_changed": False,
        },
    }


def build_report(raw_root: Path, inventory_path: Path, centerline_path: Path) -> dict[str, Any]:
    inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
    tracks = json.loads(centerline_path.read_text(encoding="utf-8"))
    geometry = load_detailed_portion_geometry_v132()
    circuits = {
        name: build_circuit(name, raw_root, inventory, tracks, geometry)
        for name in CIRCUITS
    }
    laps = [lap for circuit in circuits.values() for lap in circuit["laps"]]
    return {
        "version": "V183",
        "method": "Generalized V147 pipeline: V137 alignment, V138 projection, V140 distance-based portion timing, V145 GPS/car_data interpolation and physical interval splitting; max car_data gap 0.75 s.",
        "source": {
            "raw_telemetry": "V180 artifact from GitHub Actions run 51137541833",
            "inventory": "V180/telemetry_inventory_v180.json",
            "centerlines": "V141/tumftm_track_centerlines_v141.json",
            "portion_geometry": "V132/f1_detailed_portion_chrono_v132.py and portion_geometry_v132.part1-3.txt",
        },
        "summary": {
            "circuits": len(circuits),
            "selected_laps": len(laps),
            "physical_portions": sum(x["physical_portion_count"] for x in circuits.values()),
            "all_laps_time_conserved": all(x["time_conserved"] for x in laps),
            "all_circuits_six_distinct_reference_drivers": all(
                len({lap["driver_number_2024_reference"] for lap in circuit["laps"]}) == 6
                for circuit in circuits.values()
            ),
            "all_laps_mean_projection_error_under_10m": all(
                lap["gps_mean_projection_error_m"] < 10 for lap in laps
            ),
            "max_alignment_rmse_m": max(c["alignment"]["rmse_m"] for c in circuits.values()),
            "max_gps_mean_projection_error_m": max(lap["gps_mean_projection_error_m"] for lap in laps),
            "max_gps_max_projection_error_m": max(lap["gps_max_projection_error_m"] for lap in laps),
            "min_telemetry_coverage_pct_of_official_lap": min(lap["telemetry_coverage_pct_of_official_lap"] for lap in laps),
            "invalid_car_data_samples_excluded": sum(
                circuit["conclusion"]["invalid_car_data_samples_excluded"] for circuit in circuits.values()
            ),
        },
        "circuits": circuits,
        "governance": {
            "reference_drivers_are_instrumentation_only": True,
            "game_driver_scores_modified": False,
            "coefficients_modified": False,
            "sporting_rules_modified": False,
            "telemetry_exposures_added_to_lap_times": False,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-root", type=Path, required=True)
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--centerlines", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = build_report(args.raw_root, args.inventory, args.centerlines)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False))
    for name, circuit in report["circuits"].items():
        print(json.dumps({
            "circuit": name,
            "alignment_rmse_m": circuit["alignment"]["rmse_m"],
            "laps": circuit["selected_lap_count"],
            "portions": circuit["physical_portion_count"],
            "all_time_conserved": circuit["conclusion"]["all_six_laps_have_time_conserved_exposures"],
            "category_exposure_totals_six_laps": circuit["category_exposure_totals_six_laps"],
        }, ensure_ascii=False))


if __name__ == "__main__":
    main()
