"""Reproduce the 18-lap V178 GPS projection/synchronization audit."""
from __future__ import annotations
import argparse, csv, gzip, json
from datetime import datetime
from pathlib import Path
import numpy as np
import openpyxl
from V186.telemetry_geometry_pipeline_v186 import (
    align_closed_track, project_to_closed_centerline, unwrap_lap_distance,
    synchronize_car_data_to_gps_with_mask,
)

COORDINATE_SCALE_TO_METERS = 0.1
WITNESSES = {
    "canada": {"Canada": {"driver_63_lap_19", "driver_44_lap_19", "driver_1_lap_26", "driver_4_lap_22", "driver_81_lap_26", "driver_3_lap_24"}},
    "japan": {"Japon": {"driver_1_lap_11", "driver_11_lap_11", "driver_4_lap_9", "driver_55_lap_8", "driver_14_lap_11", "driver_81_lap_8"}},
    "austria": {"Autriche": {"driver_1_lap_17", "driver_4_lap_19", "driver_81_lap_16", "driver_63_lap_17", "driver_55_lap_17", "driver_44_lap_17"}},
}


def _timestamp(value: str) -> float:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()


def _read_csv_gz(path: Path):
    with gzip.open(path, "rt", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _load_centerlines(workbook_path: Path):
    workbook = openpyxl.load_workbook(workbook_path, data_only=True, read_only=True)
    rows = workbook["Points géométriques"].iter_rows(values_only=True)
    header = next(rows)
    index = {name: i for i, name in enumerate(header)}
    grouped = {}
    for row in rows:
        grouped.setdefault(row[index["Circuit"]], []).append((
            int(row[index["Point"]]), float(row[index["X local m"]]), float(row[index["Y local m"]])))
    workbook.close()
    return {name: np.asarray([[x, y] for _, x, y in sorted(points)], float)
            for name, points in grouped.items()}


def audit(raw_root: Path, workbook_path: Path) -> dict:
    centerlines = _load_centerlines(workbook_path)
    laps = []
    for raw_circuit, geometry_name_map in WITNESSES.items():
        geometry_name = next(iter(geometry_name_map))
        expected = next(iter(geometry_name_map.values()))
        folders = {p.name for p in (raw_root / raw_circuit).glob("driver_*_lap_*") if p.is_dir()}
        if folders != expected:
            raise ValueError(f"{raw_circuit}: witness mismatch; missing={sorted(expected-folders)}, extra={sorted(folders-expected)}")
        for folder in sorted(expected):
            base = raw_root / raw_circuit / folder
            gps, car = _read_csv_gz(base / "location.csv.gz"), _read_csv_gz(base / "car_data.csv.gz")
            gps_t = np.asarray([_timestamp(x["date"]) for x in gps])
            car_t = np.asarray([_timestamp(x["date"]) for x in car])
            if np.any(np.diff(gps_t) <= 0) or np.any(np.diff(car_t) <= 0):
                raise ValueError(f"{folder}: timestamps not strictly increasing")
            max_gap = float(np.max(np.diff(gps_t)))
            if max_gap > 1.0:
                raise ValueError(f"{folder}: GPS gap {max_gap:.3f}s exceeds 1s gate")
            gps_xy = np.asarray([[float(x["x"]), float(x["y"])] for x in gps]) * COORDINATE_SCALE_TO_METERS
            aligned, _ = align_closed_track(gps_xy, centerlines[geometry_name])
            wrapped, cross_track, _, track_length = project_to_closed_centerline(aligned, centerlines[geometry_name])
            distance, direction = unwrap_lap_distance(wrapped, track_length)
            synchronized_s, overlap = synchronize_car_data_to_gps_with_mask(
                car_t, gps_t, distance, max_gps_gap_s=0.75)
            if overlap.sum() < 0.98 * len(car_t):
                raise ValueError(f"{folder}: less than 98% of car_data samples covered by continuous GPS brackets")
            synchronized_s = synchronized_s[overlap]
            laps.append({
                "circuit": raw_circuit, "lap": folder, "gps_samples": len(gps), "car_samples": len(car),
                "gps_coverage_pct": round(100 * distance[-1] / track_length, 3),
                "cross_track_rmse_m": round(float(np.sqrt(np.mean(cross_track**2))), 3),
                "cross_track_p95_m": round(float(np.quantile(cross_track, .95)), 3),
                "cross_track_max_m": round(float(np.max(cross_track)), 3),
                "max_gps_gap_s": round(max_gap, 3),
                "car_samples_with_gps_pct": round(100 * overlap.mean(), 3),
                "synchronized_distance_span_m": round(float(synchronized_s[-1] - synchronized_s[0]), 1),
                "direction": direction,
            })
    summary = {}
    for circuit in WITNESSES:
        group = [x for x in laps if x["circuit"] == circuit]
        summary[circuit] = {
            "laps": len(group),
            "max_cross_track_rmse_m": max(x["cross_track_rmse_m"] for x in group),
            "max_cross_track_p95_m": max(x["cross_track_p95_m"] for x in group),
            "min_gps_coverage_pct": min(x["gps_coverage_pct"] for x in group),
            "min_car_samples_with_gps_pct": min(x["car_samples_with_gps_pct"] for x in group),
            "all_forward": all(x["direction"] == "forward" for x in group),
        }
    return {"version": "V186 diagnostic 15", "summary": summary, "laps": laps,
            "feature_volumes_validated": False, "pilot_seconds_calculated": False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-root", type=Path, required=True)
    parser.add_argument("--geometry-workbook", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.raw_root, args.geometry_workbook)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
