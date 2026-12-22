from __future__ import annotations

import argparse
import csv
import gzip
import json
from pathlib import Path
from typing import Any

import numpy as np
import openpyxl
from scipy.spatial import cKDTree

COORDINATE_SCALE_TO_METERS = 0.1
MAX_ALIGNMENT_RMSE_M = 10.0
MIN_CENTERLINE_COVERAGE_PCT = 95.0
MIN_DIRECTION_CONSISTENCY_PCT = 95.0
PASS_LENGTH_ERROR_PCT = 1.0
MAX_LENGTH_ERROR_PCT = 2.0
MAX_CENTERLINE_STEP_M = 1.0

CIRCUIT_MAP = {
    "abu_dhabi": "Abu Dhabi",
    "australia": "Australia",
    "austria": "Autriche",
    "barcelona": "Espagne",
    "brazil": "Brazil",
    "canada": "Canada",
    "china": "Chine",
    "japan": "Japon",
    "mexico": "Mexico",
    "zandvoort": "Zandvoort",
    "austin": "États-Unis",
    "imola": "Imola",
}


def kabsch(source: np.ndarray, target: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    source_center = source.mean(axis=0)
    target_center = target.mean(axis=0)
    x, y = source - source_center, target - target_center
    u, _, vt = np.linalg.svd(x.T @ y)
    correction = np.eye(2)
    correction[-1, -1] = np.linalg.det(u @ vt)
    rotation = u @ correction @ vt
    return rotation, target_center - source_center @ rotation


def rigid_icp_alignment(points_m: np.ndarray, centerline_m: np.ndarray) -> dict[str, float]:
    if len(points_m) < 20 or len(centerline_m) < 100:
        raise ValueError("Insufficient GPS or centerline points")
    tree = cKDTree(centerline_m)
    best = None
    for degrees in range(0, 360, 45):
        angle = np.deg2rad(degrees)
        r0 = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
        transformed = (points_m - points_m.mean(axis=0)) @ r0 + centerline_m.mean(axis=0)
        previous = float("inf")
        for _ in range(25):
            distances, nearest = tree.query(transformed, k=1)
            keep = distances <= np.quantile(distances, 0.85)
            rotation, translation = kabsch(points_m[keep], centerline_m[nearest[keep]])
            transformed = points_m @ rotation + translation
            distances, _ = tree.query(transformed, k=1)
            trimmed = np.sort(distances)[:max(5, int(0.85 * len(distances)))]
            rmse = float(np.sqrt(np.mean(trimmed**2)))
            if abs(previous - rmse) < 1e-5:
                break
            previous = rmse
        distances, nearest = tree.query(transformed, k=1)
        trimmed = np.sort(distances)[:max(5, int(0.85 * len(distances)))]
        score = float(np.sqrt(np.mean(trimmed**2)))
        if best is None or score < best[0]:
            best = (score, distances, nearest)

    _, distances, nearest = best
    unique = np.sort(np.unique(nearest))
    gaps = np.diff(np.r_[unique, unique[0] + len(centerline_m)])
    coverage = 100.0 * (1.0 - float(np.max(gaps)) / len(centerline_m))
    delta = np.diff(nearest)
    forward, backward = np.mod(delta, len(centerline_m)), np.mod(-delta, len(centerline_m))
    direction = 100.0 * max(float(np.mean(forward < len(centerline_m) / 2)),
                            float(np.mean(backward < len(centerline_m) / 2)))
    return {
        "alignment_rmse_m": round(float(np.sqrt(np.mean(distances**2))), 3),
        "median_distance_m": round(float(np.median(distances)), 3),
        "p95_distance_m": round(float(np.quantile(distances, 0.95)), 3),
        "centerline_coverage_pct": round(coverage, 3),
        "direction_consistency_pct": round(direction, 3),
    }


def read_gps_points(path: Path) -> np.ndarray:
    with gzip.open(path, "rt", newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    timestamps = [row["date"] for row in rows]
    if timestamps != sorted(timestamps):
        raise ValueError(f"GPS timestamps are not ordered: {path}")
    points = np.asarray([[float(row["x"]), float(row["y"])] for row in rows], dtype=float)
    return points * COORDINATE_SCALE_TO_METERS


def path_length(points: np.ndarray) -> float:
    return float(np.linalg.norm(np.diff(points, axis=0), axis=1).sum() + np.linalg.norm(points[-1] - points[0]))


def densify_closed_polyline(points: np.ndarray, max_step_m: float = MAX_CENTERLINE_STEP_M) -> np.ndarray:
    """Densify the existing closed polyline without smoothing or moving its vertices."""
    if len(points) < 3 or max_step_m <= 0:
        raise ValueError("A closed polyline and a positive maximum step are required")
    dense = []
    for index, start in enumerate(points):
        end = points[(index + 1) % len(points)]
        span = float(np.linalg.norm(end - start))
        parts = max(1, int(np.ceil(span / max_step_m)))
        for part in range(parts):
            dense.append(start + (end - start) * (part / parts))
    return np.asarray(dense, dtype=float)


def classify_status(max_rmse: float, min_coverage: float, min_direction: float, length_error_pct: float) -> str:
    if (max_rmse >= MAX_ALIGNMENT_RMSE_M or min_coverage < MIN_CENTERLINE_COVERAGE_PCT
            or min_direction < MIN_DIRECTION_CONSISTENCY_PCT or abs(length_error_pct) > MAX_LENGTH_ERROR_PCT):
        return "reject"
    if abs(length_error_pct) > PASS_LENGTH_ERROR_PCT:
        return "conditional_layout_check"
    return "pass"


def load_geometry_workbook(path: Path) -> tuple[dict[str, np.ndarray], dict[str, dict[str, Any]]]:
    workbook = openpyxl.load_workbook(path, data_only=True, read_only=True)
    summary_rows = list(workbook["Synthèse 18 circuits"].iter_rows(values_only=True))
    summary_index = {name: i for i, name in enumerate(summary_rows[0])}
    metadata = {}
    for row in summary_rows[1:]:
        name = row[summary_index["Circuit"]]
        metadata[name] = {
            "reference_length_m": float(row[summary_index["Longueur de référence GeoJSON m"]]),
            "geometry_source": str(row[summary_index["Source géométrie"]]),
            "geometry_quality": str(row[summary_index["Qualité / réserve"]]),
        }

    points_rows = workbook["Points géométriques"].iter_rows(values_only=True)
    index = {name: i for i, name in enumerate(next(points_rows))}
    grouped: dict[str, list[tuple[int, float, float]]] = {}
    for row in points_rows:
        circuit = row[index["Circuit"]]
        grouped.setdefault(circuit, []).append((
            int(row[index["Point"]]),
            float(row[index["X local m"]]),
            float(row[index["Y local m"]]),
        ))
    tracks = {
        circuit: np.asarray([[x, y] for _, x, y in sorted(values)], dtype=float)
        for circuit, values in grouped.items()
    }
    workbook.close()
    return tracks, metadata


def audit(raw_root: Path, geometry_workbook_path: Path) -> dict[str, Any]:
    tracks, metadata = load_geometry_workbook(geometry_workbook_path)
    circuits, laps, exclusions = [], [], []

    for raw_circuit, geometry_name in CIRCUIT_MAP.items():
        if geometry_name not in tracks:
            exclusions.append({"circuit": raw_circuit, "reason": "No geometry points in the source workbook."})
            continue
        original_centerline = tracks[geometry_name]
        source_meta = metadata[geometry_name]
        if len(original_centerline) < 3:
            exclusions.append({
                "circuit": raw_circuit,
                "reason": f"Only {len(original_centerline)} geometry points from {source_meta['geometry_source']}; insufficient for a closed polyline.",
            })
            continue
        original_point_count = len(original_centerline)
        centerline_length = path_length(original_centerline)
        centerline = densify_closed_polyline(original_centerline, MAX_CENTERLINE_STEP_M)
        ref_length = source_meta["reference_length_m"]
        length_error = 100.0 * (centerline_length - ref_length) / ref_length
        files = sorted((raw_root / raw_circuit).glob("driver_*_lap_*/location.csv.gz"))
        if len(files) != 6:
            raise ValueError(f"Expected six GPS laps for {raw_circuit}, found {len(files)}")
        for path in files:
            gps = read_gps_points(path)
            laps.append({
                "circuit": raw_circuit, "lap_ref": path.parent.name, "gps_samples": len(gps),
                "gps_path_m": round(path_length(gps), 3),
                **rigid_icp_alignment(gps, centerline),
            })
        group = [lap for lap in laps if lap["circuit"] == raw_circuit]
        max_rmse = max(x["alignment_rmse_m"] for x in group)
        min_coverage = min(x["centerline_coverage_pct"] for x in group)
        min_direction = min(x["direction_consistency_pct"] for x in group)
        circuits.append({
            "circuit": raw_circuit, "laps": len(group),
            "geometry_source": source_meta["geometry_source"],
            "geometry_quality": source_meta["geometry_quality"],
            "geometry_points": original_point_count,
            "densified_geometry_points": len(centerline),
            "centerline_max_segment_m": MAX_CENTERLINE_STEP_M,
            "centerline_length_m": round(centerline_length, 3),
            "reference_geojson_length_m": ref_length,
            "centerline_length_error_pct": round(length_error, 3),
            "median_gps_path_length_m": round(float(np.median([x["gps_path_m"] for x in group])), 3),
            "median_alignment_rmse_m": round(float(np.median([x["alignment_rmse_m"] for x in group])), 3),
            "max_alignment_rmse_m": max_rmse,
            "median_p95_distance_m": round(float(np.median([x["p95_distance_m"] for x in group])), 3),
            "max_p95_distance_m": max(x["p95_distance_m"] for x in group),
            "min_centerline_coverage_pct": min_coverage,
            "min_direction_consistency_pct": min_direction,
            "status": classify_status(max_rmse, min_coverage, min_direction, length_error),
        })

    counts = {s: sum(x["status"] == s for x in circuits) for s in ("pass", "conditional_layout_check", "reject")}
    return {
        "version": "V182",
        "sources": {
            "raw_telemetry": "V180 artifact v180-openf1-qualifying-raw from GitHub Actions run 51137541833; SHA-256 ef674f9e218d89845bc9dfd392f3c8ed910c118112145e555044b79fe98e575d; 2024 qualifying reference laps only",
            "geometry_workbook": geometry_workbook_path.name,
            "geometry_workbook_sha256": "91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e",
        },
        "method": {
            "coordinate_scale_to_meters": COORDINATE_SCALE_TO_METERS,
            "fit": "rigid 2D rotation + translation; no scale fitting; multi-start ICP; 85% trimmed fit, full-point metrics reported",
            "max_alignment_rmse_m": MAX_ALIGNMENT_RMSE_M,
            "min_centerline_coverage_pct": MIN_CENTERLINE_COVERAGE_PCT,
            "min_direction_consistency_pct": MIN_DIRECTION_CONSISTENCY_PCT,
            "length_error_status": "pass <=1%; conditional >1% and <=2%; reject >2%",
            "closed_loop_length": True,
            "interpolation": False,
            "centerline_densification": "Linear interpolation along the original closed polyline; maximum segment length 1.0 m; no smoothing, scaling or geometry deformation.",
            "distance_metric": "Nearest vertex on the densified polyline, approximating point-to-segment distance with <=0.5 m discretization error.",
        },
        "summary": {
            "circuits_with_detailed_geometry": len(circuits), "laps": len(laps),
            "pass": counts["pass"], "conditional_layout_check": counts["conditional_layout_check"],
            "reject": counts["reject"],
            "max_alignment_rmse_m": max(x["max_alignment_rmse_m"] for x in circuits),
            "max_alignment_rmse_accepted_m": max(x["max_alignment_rmse_m"] for x in circuits if x["status"] == "pass"),
        },
        "circuits": circuits,
        "laps": laps,
        "exclusions": exclusions,
        "governance": {
            "game_driver_scores_used": False, "game_coefficients_modified": False,
            "sporting_rules_modified": False, "2024_drivers_are_instrumentation_only": True,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-root", type=Path, required=True)
    parser.add_argument("--geometry-workbook", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.raw_root, args.geometry_workbook)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False))
    for circuit in result["circuits"]:
        print(json.dumps(circuit, ensure_ascii=False))


if __name__ == "__main__":
    main()
