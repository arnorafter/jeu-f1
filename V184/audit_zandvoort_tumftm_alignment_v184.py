"""V184 — test the dense TUMFTM Zandvoort centerline against original 2024 GPS."""
from __future__ import annotations
import argparse, csv, gzip, json
from pathlib import Path
from typing import Any
import numpy as np
from scipy.spatial import cKDTree

MAX_ALIGNMENT_RMSE_M = 10.0
MIN_CENTERLINE_COVERAGE_PCT = 95.0
MIN_DIRECTION_CONSISTENCY_PCT = 95.0
PASS_LENGTH_ERROR_PCT = 1.0
MAX_LENGTH_ERROR_PCT = 2.0

def kabsch(source: np.ndarray, target: np.ndarray):
    source_center, target_center = source.mean(axis=0), target.mean(axis=0)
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
            rmse = float(np.sqrt(np.mean(trimmed ** 2)))
            if abs(previous - rmse) < 1e-5: break
            previous = rmse
        distances, nearest = tree.query(transformed, k=1)
        trimmed = np.sort(distances)[:max(5, int(0.85 * len(distances)))]
        score = float(np.sqrt(np.mean(trimmed ** 2)))
        if best is None or score < best[0]: best = (score, distances, nearest)
    _, distances, nearest = best
    unique = np.sort(np.unique(nearest))
    gaps = np.diff(np.r_[unique, unique[0] + len(centerline_m)])
    coverage = 100.0 * (1.0 - float(np.max(gaps)) / len(centerline_m))
    delta = np.diff(nearest)
    forward = np.mod(delta, len(centerline_m))
    backward = np.mod(-delta, len(centerline_m))
    direction = 100.0 * max(float(np.mean(forward < len(centerline_m) / 2)), float(np.mean(backward < len(centerline_m) / 2)))
    return {"alignment_rmse_m": round(float(np.sqrt(np.mean(distances ** 2))), 3), "median_distance_m": round(float(np.median(distances)), 3), "p95_distance_m": round(float(np.quantile(distances, 0.95)), 3), "centerline_coverage_pct": round(coverage, 3), "direction_consistency_pct": round(direction, 3)}

def read_gps_points(path: Path) -> np.ndarray:
    with gzip.open(path, "rt", newline="", encoding="utf-8") as handle: rows = list(csv.DictReader(handle))
    dates = [row["date"] for row in rows]
    if dates != sorted(dates): raise ValueError(f"GPS timestamps are not ordered: {path}")
    return np.asarray([[float(row["x"]), float(row["y"]) ] for row in rows], dtype=float) * 0.1

def path_length(points: np.ndarray) -> float:
    return float(np.linalg.norm(np.diff(points, axis=0), axis=1).sum() + np.linalg.norm(points[-1] - points[0]))

def classify_status(max_rmse: float, min_coverage: float, min_direction: float, length_error_pct: float) -> str:
    if (max_rmse >= MAX_ALIGNMENT_RMSE_M or min_coverage < MIN_CENTERLINE_COVERAGE_PCT or min_direction < MIN_DIRECTION_CONSISTENCY_PCT or abs(length_error_pct) > MAX_LENGTH_ERROR_PCT): return "reject"
    if abs(length_error_pct) > PASS_LENGTH_ERROR_PCT: return "conditional_layout_check"
    return "pass"

def audit_zandvoort_v184(raw_root: Path, centerline_file: Path, v182_summary_file: Path) -> dict[str, Any]:
    tracks = json.loads(centerline_file.read_text(encoding="utf-8"))["tracks"]
    track = next(row for row in tracks if row["file"] == "Zandvoort")
    centerline = np.asarray(track["points"], dtype=float)
    reference = json.loads(v182_summary_file.read_text(encoding="utf-8"))
    old = next(row for row in reference["circuits"] if row["circuit"] == "zandvoort")
    files = sorted((raw_root / "zandvoort").glob("driver_*_lap_*/location.csv.gz"))
    if len(files) != 6: raise ValueError(f"Expected six original Zandvoort GPS laps, found {len(files)}")
    laps = []
    for path in files:
        gps = read_gps_points(path)
        laps.append({"lap_ref": path.parent.name, "gps_samples": len(gps), "gps_path_m": round(path_length(gps), 3), **rigid_icp_alignment(gps, centerline)})
    centerline_length = path_length(centerline)
    length_error = 100.0 * (centerline_length - float(old["reference_geojson_length_m"])) / float(old["reference_geojson_length_m"])
    max_rmse = max(x["alignment_rmse_m"] for x in laps)
    min_coverage = min(x["centerline_coverage_pct"] for x in laps)
    min_direction = min(x["direction_consistency_pct"] for x in laps)
    return {"version": "V184", "circuit": "Zandvoort", "candidate_centerline": "V141 TUMFTM", "centerline_points": len(centerline), "centerline_length_m": round(centerline_length, 3), "reference_geojson_length_m": old["reference_geojson_length_m"], "centerline_length_error_pct": round(length_error, 3), "max_alignment_rmse_m": max_rmse, "min_centerline_coverage_pct": min_coverage, "min_direction_consistency_pct": min_direction, "status": classify_status(max_rmse, min_coverage, min_direction, length_error), "laps": laps, "governance": {"no_scaling_applied": True, "source_gps_modified": False, "production_chronos_modified": False, "production_coefficients_modified": False, "sporting_rules_modified": False}}

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-root", type=Path, default=Path("V180/raw"))
    parser.add_argument("--centerline", type=Path, default=Path("V141/tumftm_track_centerlines_v141.json"))
    parser.add_argument("--v182-summary", type=Path, default=Path("V182/alignment_audit_v182_summary.json"))
    parser.add_argument("--output", type=Path, default=Path("V184/zandvoort_tumftm_alignment_v184.json"))
    args = parser.parse_args()
    result = audit_zandvoort_v184(args.raw_root, args.centerline, args.v182_summary)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\\n", encoding="utf-8")
    print("V184_REPORT=" + json.dumps(result, ensure_ascii=False))

if __name__ == "__main__": main()