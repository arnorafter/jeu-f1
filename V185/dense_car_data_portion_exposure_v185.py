"""V185 — dense car_data exposure mapped onto V132 portions for 10 candidates.

Uses exact V180.1 V140 dry-lap references, V141 TUMFTM centerlines, V132
portion geometry, a rigid no-scale GPS alignment, and the V145 dropout-safe
car_data exposure allocator. Research only; production chronos remain frozen.
"""
from __future__ import annotations
import argparse, csv, gzip, json, math
from datetime import datetime
from pathlib import Path
from typing import Any
import numpy as np
from scipy.spatial import cKDTree
from V132.f1_detailed_portion_chrono_v132 import load_detailed_portion_geometry_v132
from V145.f1_brake_throttle_portion_analysis_v145 import map_car_data_exposure_to_portions_v145

ROOT = Path(__file__).resolve().parent.parent
RAW_ROOT = ROOT / "V180" / "raw"
TRACKS_FILE = ROOT / "V141" / "tumftm_track_centerlines_v141.json"
CANDIDATES = (
    ("mexico", "Mexico", "MexicoCity"), ("canada", "Canada", "Montreal"),
    ("brazil", "Brazil", "SaoPaulo"), ("australia", "Australia", "Melbourne"),
    ("monza", "Monza", "Monza"), ("barcelona", "Espagne", "Catalunya"),
    ("austria", "Autriche", "Spielberg"), ("japan", "Japon", "Suzuka"),
    ("austin", "États-Unis", "Austin"), ("china", "Chine", "Shanghai"),
)
MAX_ALIGNMENT_RMSE_M = 10.0
MIN_CENTERLINE_COVERAGE_PCT = 95.0
MIN_DIRECTION_CONSISTENCY_PCT = 95.0
MIN_EFFECTIVE_COVERAGE_PCT = 94.0

def _timestamp(value: str) -> float:
    return datetime.fromisoformat(value.strip().replace("Z", "+00:00")).timestamp()

def _read_gps(path: Path):
    with gzip.open(path, "rt", newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    times = [_timestamp(row["date"]) for row in rows]
    if any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError(f"GPS timestamps are not strictly increasing: {path}")
    points = np.asarray([[float(row["x"]), float(row["y"])] for row in rows], dtype=float) * 0.1
    return points, times

def _read_car_data(path: Path):
    with gzip.open(path, "rt", newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    raw = [{
        "driver_number": int(row["driver_number"]), "timestamp_s": _timestamp(row["date"]),
        "brake": float(row["brake"]), "throttle": float(row["throttle"]), "speed": float(row["speed"]),
    } for row in rows]
    if any(b["timestamp_s"] <= a["timestamp_s"] for a, b in zip(raw, raw[1:])):
        raise ValueError(f"car_data timestamps are not strictly increasing: {path}")
    if len({row["driver_number"] for row in raw}) != 1:
        raise ValueError(f"car_data lap mixes driver identities: {path}")
    valid, invalid = [], []
    for row in raw:
        values = (row["brake"], row["throttle"], row["speed"])
        if not all(math.isfinite(value) for value in values):
            invalid.append(row)
        elif not (0 <= row["brake"] <= 100 and 0 <= row["throttle"] <= 100 and row["speed"] >= 0):
            # Preserve the raw reading in diagnostics; never clamp or reinterpret it.
            invalid.append(row)
        else:
            valid.append(row)
    if len(valid) < 2:
        raise ValueError(f"Too few in-range car_data samples after quality filtering: {path}")
    return valid, invalid, raw[0]["timestamp_s"], raw[-1]["timestamp_s"], len(raw)

def _kabsch(source: np.ndarray, target: np.ndarray):
    source_center, target_center = source.mean(axis=0), target.mean(axis=0)
    x, y = source - source_center, target - target_center
    u, _, vt = np.linalg.svd(x.T @ y)
    correction = np.eye(2)
    correction[-1, -1] = np.linalg.det(u @ vt)
    rotation = u @ correction @ vt
    return rotation, target_center - source_center @ rotation

def _rigid_alignment(points: np.ndarray, centerline: np.ndarray):
    if len(points) < 20 or len(centerline) < 100:
        raise ValueError("Insufficient GPS or centerline points")
    tree = cKDTree(centerline)
    best = None
    for degrees in range(0, 360, 45):
        angle = np.deg2rad(degrees)
        r0 = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
        transformed = (points - points.mean(axis=0)) @ r0 + centerline.mean(axis=0)
        previous = float("inf")
        for _ in range(25):
            distances, nearest = tree.query(transformed, k=1)
            keep = distances <= np.quantile(distances, 0.85)
            rotation, translation = _kabsch(points[keep], centerline[nearest[keep]])
            transformed = points @ rotation + translation
            distances, _ = tree.query(transformed, k=1)
            trimmed = np.sort(distances)[:max(5, int(0.85 * len(distances)))]
            rmse = float(np.sqrt(np.mean(trimmed ** 2)))
            if abs(previous - rmse) < 1e-5:
                break
            previous = rmse
        distances, nearest = tree.query(transformed, k=1)
        trimmed = np.sort(distances)[:max(5, int(0.85 * len(distances)))]
        score = float(np.sqrt(np.mean(trimmed ** 2)))
        if best is None or score < best[0]:
            best = (score, distances, nearest, rotation, translation)
    _, distances, nearest, rotation, translation = best
    unique = np.sort(np.unique(nearest))
    gaps = np.diff(np.r_[unique, unique[0] + len(centerline)])
    coverage = 100.0 * (1.0 - float(np.max(gaps)) / len(centerline))
    delta = np.diff(nearest)
    forward = np.mod(delta, len(centerline))
    backward = np.mod(-delta, len(centerline))
    forward_pct = 100.0 * float(np.mean(forward < len(centerline) / 2))
    backward_pct = 100.0 * float(np.mean(backward < len(centerline) / 2))
    direction = "forward" if forward_pct >= backward_pct else "reverse"
    angle = math.atan2(float(rotation[0, 1]), float(rotation[0, 0]))
    alignment = {
        "scale": 1.0, "rotation_rad": angle,
        "translation_x_m": float(translation[0]), "translation_y_m": float(translation[1]),
        "mirrored": False, "direction": direction,
    }
    # Ensure the V138 transform consumes the exact same rigid transform as ICP.
    cosine, sine = math.cos(angle), math.sin(angle)
    transformed_v138 = np.column_stack((
        points[:, 0] * cosine - points[:, 1] * sine + translation[0],
        points[:, 0] * sine + points[:, 1] * cosine + translation[1],
    ))
    if float(np.max(np.linalg.norm(transformed_v138 - (points @ rotation + translation), axis=1))) > 1e-6:
        raise ArithmeticError("V138 transform does not reproduce rigid ICP transform")
    metrics = {
        "alignment_rmse_m": round(float(np.sqrt(np.mean(distances ** 2))), 3),
        "median_distance_m": round(float(np.median(distances)), 3),
        "p95_distance_m": round(float(np.quantile(distances, 0.95)), 3),
        "centerline_coverage_pct": round(coverage, 3),
        "direction_consistency_pct": round(max(forward_pct, backward_pct), 3),
        "direction": direction,
    }
    return alignment, metrics

def _aggregate_portions(lap_reports: list[dict[str, Any]], portion_count: int):
    aggregate = {}
    for lap in lap_reports:
        for row in lap["portion_exposures"]:
            index = int(row["portion_index"])
            entry = aggregate.setdefault(index, {"lap_count": 0, "duration_s": 0.0, "brake_active_s": 0.0, "throttle_integral_pct_s": 0.0, "low_throttle_s": 0.0, "speed_integral_kmh_s": 0.0})
            duration = float(row["duration_s"])
            entry["lap_count"] += 1
            entry["duration_s"] += duration
            entry["brake_active_s"] += duration * float(row["brake_fraction"])
            entry["throttle_integral_pct_s"] += duration * float(row["mean_throttle_pct"])
            entry["low_throttle_s"] += duration * float(row["low_throttle_fraction"])
            entry["speed_integral_kmh_s"] += duration * float(row["mean_speed_kmh"])
    result = []
    for index in range(portion_count):
        row = aggregate.get(index)
        if row is None:
            result.append({"portion_index": index, "lap_count": 0, "duration_s": 0.0, "brake_fraction": None, "mean_throttle_pct": None, "low_throttle_fraction": None, "mean_speed_kmh": None})
            continue
        duration = row["duration_s"]
        result.append({
            "portion_index": index, "lap_count": row["lap_count"], "duration_s": round(duration, 3),
            "brake_fraction": round(row["brake_active_s"] / duration, 5) if duration else None,
            "mean_throttle_pct": round(row["throttle_integral_pct_s"] / duration, 3) if duration else None,
            "low_throttle_fraction": round(row["low_throttle_s"] / duration, 5) if duration else None,
            "mean_speed_kmh": round(row["speed_integral_kmh_s"] / duration, 3) if duration else None,
        })
    return result

def build_dense_car_data_portion_exposure_v185(raw_root: Path = RAW_ROOT) -> dict[str, Any]:
    tracks_payload = json.loads(TRACKS_FILE.read_text(encoding="utf-8"))
    tracks = {row["file"]: np.asarray(row["points"], dtype=float) for row in tracks_payload["tracks"]}
    geometry = load_detailed_portion_geometry_v132()
    results = []
    for raw_key, gp, track_file in CANDIDATES:
        if track_file not in tracks or gp not in geometry["portions_by_gp"]:
            raise ValueError(f"Missing V141/V132 geometry for {gp} ({track_file})")
        track_points = tracks[track_file]
        raw_portions = geometry["portions_by_gp"][gp]
        portions = [{"start": row["point_start"], "end": row["point_end"], "category": row["segment"], "length_m": row["length_m"]} for row in raw_portions]
        lap_dirs = sorted((raw_root / raw_key).glob("driver_*_lap_*"))
        if len(lap_dirs) != 6:
            raise ValueError(f"Expected six V180.1 reference laps for {raw_key}, found {len(lap_dirs)}")
        lap_reports = []
        for lap_dir in lap_dirs:
            gps_points, gps_times = _read_gps(lap_dir / "location.csv.gz")
            car_samples, invalid_samples, raw_start_s, raw_end_s, raw_sample_count = _read_car_data(lap_dir / "car_data.csv.gz")
            alignment, align_metrics = _rigid_alignment(gps_points, track_points)
            exposure = map_car_data_exposure_to_portions_v145(
                track_points=[tuple(x) for x in track_points],
                gps_points=[tuple(x) for x in gps_points],
                gps_timestamps_s=gps_times, alignment=alignment,
                portions=portions, car_data_samples=car_samples,
                max_sample_gap_s=0.75, max_gps_interpolation_gap_s=0.75,
            )
            total_car_elapsed = raw_end_s - raw_start_s
            boundary_excluded_s = max(0.0, car_samples[0]["timestamp_s"] - raw_start_s) + max(0.0, raw_end_s - car_samples[-1]["timestamp_s"])
            allocated = float(exposure["allocated_elapsed_s"])
            excluded = float(exposure["excluded_interval_s"]) + boundary_excluded_s
            if not math.isclose(allocated + excluded, total_car_elapsed, rel_tol=1e-9, abs_tol=1e-6):
                raise ArithmeticError(f"V185 elapsed-time accounting failed for {lap_dir}")
            coverage = 100.0 * allocated / total_car_elapsed if total_car_elapsed else 0.0
            if not exposure["time_conserved"]:
                raise ArithmeticError(f"V145 failed its internal conservation check for {lap_dir}")
            lap_reports.append({
                "driver_number": exposure["driver_number"], "lap_ref": lap_dir.name,
                "car_data_samples": raw_sample_count, "valid_car_data_samples": exposure["car_data_sample_count"], "invalid_pedal_sample_count": len(invalid_samples), "invalid_pedal_samples": [{"timestamp_s": round(row["timestamp_s"], 3), "brake": row["brake"], "throttle": row["throttle"], "speed": row["speed"]} for row in invalid_samples], "gps_samples": len(gps_points),
                "official_elapsed_car_data_s": round(total_car_elapsed, 3),
                "allocated_elapsed_s": round(allocated, 3), "excluded_interval_s": round(excluded, 3),
                "excluded_interval_count": exposure["excluded_interval_count"],
                "excluded_gps_gap_interval_count": exposure["excluded_gps_gap_interval_count"],
                "excluded_gps_gap_interval_s": round(exposure["excluded_gps_gap_interval_s"], 3),
                "effective_coverage_pct": round(coverage, 3),
                "portion_count_with_exposure": exposure["portion_count_with_exposure"],
                "portion_coverage_pct": round(100.0 * exposure["portion_count_with_exposure"] / len(portions), 3),
                "max_alignment_rmse_m": align_metrics["alignment_rmse_m"],
                "centerline_coverage_pct": align_metrics["centerline_coverage_pct"],
                "direction_consistency_pct": align_metrics["direction_consistency_pct"],
                "max_projection_error_m": round(float(exposure["max_projection_error_m"]), 3),
                "time_conserved": True,
                "effective_coverage_pass": coverage >= MIN_EFFECTIVE_COVERAGE_PCT,
                "portion_exposures": exposure["portions"],
            })
        coverages = [row["effective_coverage_pct"] for row in lap_reports]
        all_laps_pass = all(row["effective_coverage_pass"] for row in lap_reports)
        geometry_pass = all(row["max_alignment_rmse_m"] < MAX_ALIGNMENT_RMSE_M and row["centerline_coverage_pct"] >= MIN_CENTERLINE_COVERAGE_PCT and row["direction_consistency_pct"] >= MIN_DIRECTION_CONSISTENCY_PCT for row in lap_reports)
        results.append({
            "circuit": gp, "raw_key": raw_key, "track_file": track_file,
            "track_point_count": len(track_points), "portion_count": len(portions),
            "selected_lap_count": len(lap_reports), "laps": lap_reports,
            "minimum_effective_coverage_pct": min(coverages),
            "median_effective_coverage_pct": round(float(np.median(coverages)), 3),
            "laps_passing_94pct_effective_coverage": sum(row["effective_coverage_pass"] for row in lap_reports),
            "all_laps_pass_effective_coverage": all_laps_pass,
            "all_laps_pass_rigid_geometry": geometry_pass,
            "dense_mapping_status": "ready_for_portion_profile_review" if all_laps_pass and geometry_pass else "coverage_or_geometry_review_required",
            "aggregated_portion_exposures": _aggregate_portions(lap_reports, len(portions)),
        })
    total_laps = sum(row["selected_lap_count"] for row in results)
    return {
        "version": "V185", "scope": "dense_real_car_data_gps_to_v132_portion_exposure_research_only",
        "sources": {"raw_telemetry": "V180.1 exact V140 dry references; run 52168314566", "geometry": "V132 1,350 detailed portions + V141 TUMFTM centerlines", "exposure_mapper": "V145 with V271.3 GPS dropout guard"},
        "method": {"alignment": "rigid 2D rotation + translation only; scale fixed to 1.0; no mirroring", "gps_coordinate_scale_to_meters": 0.1, "max_sample_gap_s": 0.75, "max_gps_interpolation_gap_s": 0.75, "effective_coverage_gate_pct": MIN_EFFECTIVE_COVERAGE_PCT, "time_allocation": "car_data intervals split by projected physical track distance across V132 portions"},
        "summary": {"circuits_processed": len(results), "selected_laps_processed": total_laps, "invalid_pedal_samples_excluded": sum(lap["invalid_pedal_sample_count"] for circuit in results for lap in circuit["laps"]), "laps_passing_94pct_effective_coverage": sum(row["laps_passing_94pct_effective_coverage"] for row in results), "circuits_ready_for_portion_profile_review": sum(row["dense_mapping_status"] == "ready_for_portion_profile_review" for row in results), "total_v132_portions_across_candidates": sum(row["portion_count"] for row in results)},
        "circuits": results,
        "governance": {"production_chronos_modified": False, "v132_provisional_speeds_replaced": False, "production_coefficients_modified": False, "driver_scores_used": False, "sporting_rules_modified": False, "game_simulation_started": False},
    }

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-root", type=Path, default=RAW_ROOT)
    parser.add_argument("--output", type=Path, default=ROOT / "V185" / "dense_car_data_portion_exposure_v185.json")
    args = parser.parse_args()
    result = build_dense_car_data_portion_exposure_v185(args.raw_root)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("V185_SUMMARY=" + json.dumps(result["summary"], ensure_ascii=False))
    for circuit in result["circuits"]:
        print("V185_CIRCUIT=" + json.dumps({k: v for k, v in circuit.items() if k != "laps" and k != "aggregated_portion_exposures"}, ensure_ascii=False))

if __name__ == "__main__": main()