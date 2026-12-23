"""Replay the 18 V178 witness laps against the reconstructed V186 pipeline."""
from __future__ import annotations
import argparse, base64, csv, gzip, json, lzma, traceback
from datetime import datetime
from pathlib import Path
import numpy as np
from V186.telemetry_geometry_pipeline_v186 import (
    align_closed_track, project_to_closed_centerline, unwrap_lap_distance,
    synchronize_car_data_to_gps_with_mask,
)
from V186.projected_interval_allocation_v186 import classify_projected_intervals
from V137.f1_gps_portion_alignment_v137 import align_gps_to_track_v137
from V138.f1_gps_sample_projection_v138 import transform_gps_points_v138

WITNESSES = {
    "canada": "Canada",
    "japan": "Japon",
    "austria": "Autriche",
}
EXPECTED = {
    "canada": {"driver_63_lap_19", "driver_44_lap_19", "driver_1_lap_26", "driver_4_lap_22", "driver_81_lap_26", "driver_3_lap_24"},
    "japan": {"driver_1_lap_11", "driver_11_lap_11", "driver_4_lap_9", "driver_55_lap_8", "driver_14_lap_11", "driver_81_lap_8"},
    "austria": {"driver_1_lap_17", "driver_4_lap_19", "driver_81_lap_16", "driver_63_lap_17", "driver_55_lap_17", "driver_44_lap_17"},
}
FEATURES = ("strong_braking", "medium_braking", "fast_corner", "slow_corner",
            "acceleration_performance")


def _ts(value: str) -> float:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()


def _read_gz(path: Path):
    with gzip.open(path, "rt", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _load_portions(path: Path):
    encoded = path.read_text(encoding="ascii").strip()
    payload = json.loads(lzma.decompress(base64.b64decode(encoded)).decode("utf-8"))
    if payload.get("source_sha256") != "91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e":
        raise ValueError("unexpected geometry workbook fingerprint")
    return payload["circuits"]


def _load_references(path: Path):
    payload = json.loads(path.read_text(encoding="utf-8"))
    out = {}
    for circuit in payload["circuits"]:
        key = {"Canada": "canada", "Japan": "japan", "Japon": "japan",
               "Austria": "austria", "Autriche": "austria"}.get(circuit["circuit"])
        if key is not None:
            out[key] = {feature: circuit["category_summary"][feature]
                        for feature in ("strong_braking", "medium_braking", "fast_corner", "slow_corner")}
            out[key]["acceleration_reference_families_unresolved"] = {
                "acceleration_out_corner": circuit["category_summary"]["acceleration_out_corner"],
                "acceleration_relaunch": circuit["category_summary"]["acceleration_relaunch"],
            }
    return out

def _reverse_portion_orientation(portions: list[dict], track_length_m: float) -> list[dict]:
    reversed_rows = []
    for portion in portions:
        row = dict(portion)
        row["start_m"] = (track_length_m - (float(portion["start_m"]) +
                                             float(portion["length_m"]))) % track_length_m
        reversed_rows.append(row)
    return sorted(reversed_rows, key=lambda row: float(row["start_m"]))


def audit(raw_root: Path, repository_root: Path, overlap_policy: str = "preserve",
          min_positive_acceleration_mps2: float = 0.0,
          medium_braking_min_mps2: float = 0.0,
          medium_braking_max_mps2: float | None = None,
          alignment_method: str = "rigid_icp", speed_filter: str = "none") -> dict:
    if alignment_method not in {"rigid_icp", "v137_similarity"}:
        raise ValueError("unknown alignment_method")
    portions_by_circuit = _load_portions(repository_root / "V186/v178_witness_portions_v186.lzma.b64")
    centerline_payload = json.loads((repository_root / "V141/tumftm_track_centerlines_v141.json").read_text(encoding="utf-8"))
    centerlines = {row["circuit"]: np.asarray(row["points"], dtype=float)
                   for row in centerline_payload["tracks"]}
    references = _load_references(repository_root / "V186/reference_v178_seven_circuit_event_validation.json")
    results = {}
    for raw_circuit, geometry_name in WITNESSES.items():
        expected = EXPECTED[raw_circuit]
        folders = {p.name for p in (raw_root / raw_circuit).glob("driver_*_lap_*") if p.is_dir()}
        if folders != expected:
            raise ValueError(f"{raw_circuit}: witness mismatch; missing={sorted(expected-folders)}, extra={sorted(folders-expected)}")
        aggregate = {feature: 0.0 for feature in FEATURES}
        mean_sums = {feature: {"acceleration": 0.0, "deceleration": 0.0,
                               "throttle": 0.0, "speed": 0.0, "weight": 0.0}
                     for feature in FEATURES}
        metrics = {"laps": 0, "valid_distance_m": 0.0, "classified_distance_m": 0.0,
                   "out_candidate_distance_m": 0.0, "relaunch_candidate_distance_m": 0.0,
                   "ambiguous_overlap_distance_m": 0.0, "excluded_gps_intervals": 0,
                   "excluded_gap_s": 0.0, "min_gps_coverage_pct": 100.0,
                   "max_cross_track_rmse_m": 0.0, "max_alignment_fit_rmse_m": 0.0,
                   "window_valid_intervals": 0,
                   "brake_active_intervals": 0, "braking_candidate_intervals": 0,
                   "positive_acceleration_intervals": 0}
        lap_rows = []
        line = centerlines[geometry_name]
        portions = portions_by_circuit[geometry_name]
        track_length = float(np.linalg.norm(line - np.roll(line, -1, axis=0), axis=1).sum())
        for folder in sorted(expected):
            base = raw_root / raw_circuit / folder
            gps, car = _read_gz(base / "location.csv.gz"), _read_gz(base / "car_data.csv.gz")
            gps_t = np.asarray([_ts(x["date"]) for x in gps])
            car_t = np.asarray([_ts(x["date"]) for x in car])
            gps_xy = np.asarray([[float(x["x"]), float(x["y"])] for x in gps]) * 0.1
            lap_portions = portions
            if alignment_method == "v137_similarity":
                fit = align_gps_to_track_v137(line.tolist(), gps_xy.tolist(), sample_count=300)
                aligned = np.asarray(transform_gps_points_v138(gps_xy.tolist(), fit), dtype=float)
                alignment_rmse = float(fit["rmse_m"])
            else:
                aligned, alignment_rmse = align_closed_track(gps_xy, line)
                fit = {"direction": "forward", "mirrored": False, "scale": 1.0}
            wrapped_s, cross_track, _, projected_length = project_to_closed_centerline(aligned, line)
            if abs(projected_length-track_length) > 1.0:
                raise ValueError(f"{folder}: projected centerline length mismatch")
            if fit["direction"] == "reverse":
                wrapped_s = np.mod(-wrapped_s, projected_length)
                lap_portions = _reverse_portion_orientation(portions, projected_length)
            distance_s, direction = unwrap_lap_distance(wrapped_s, projected_length)
            if direction != "forward":
                raise ValueError(f"{folder}: alignment produced inconsistent projected direction")
            car_s, gps_valid = synchronize_car_data_to_gps_with_mask(
                car_t, gps_t, distance_s, max_gps_gap_s=0.75)
            car_s = car_s + wrapped_s[0]
            speed = np.asarray([float(x["speed"]) for x in car])
            throttle = np.asarray([float(x["throttle"]) for x in car])
            brake = np.asarray([float(x["brake"]) for x in car])
            rpm = np.asarray([float(x["rpm"]) for x in car])
            result = classify_projected_intervals(
                car_t, speed, throttle, brake, rpm, car_s, lap_portions,
                projected_length, gps_valid=gps_valid,
                overlap_policy=overlap_policy,
                min_positive_acceleration_mps2=min_positive_acceleration_mps2,
                medium_braking_min_mps2=medium_braking_min_mps2,
                medium_braking_max_mps2=medium_braking_max_mps2,
                speed_filter=speed_filter,
            )
            for feature in FEATURES:
                aggregate[feature] += result["feature_distance_m"][feature]
                d = result["feature_distance_m"][feature]
                m = result["feature_means"][feature]
                mean_sums[feature]["throttle"] += m["mean_throttle_pct"] * d
                mean_sums[feature]["speed"] += m["mean_speed_kmh"] * d
                mean_sums[feature]["weight"] += d
                mean_sums[feature]["acceleration"] += m["mean_acceleration_mps2"] * d
                mean_sums[feature]["deceleration"] += m["mean_deceleration_mps2"] * d
            metrics["laps"] += 1
            for key in ("valid_distance_m", "classified_distance_m",
                        "out_candidate_distance_m", "relaunch_candidate_distance_m",
                        "ambiguous_overlap_distance_m", "excluded_gap_s",
                        "window_valid_intervals", "brake_active_intervals",
                        "braking_candidate_intervals", "positive_acceleration_intervals"):
                metrics[key] += result[key]
            metrics["excluded_gps_intervals"] += result["excluded_gps_intervals"]
            metrics["min_gps_coverage_pct"] = min(
                metrics["min_gps_coverage_pct"], 100.0 * float(gps_valid.mean()))
            rmse = float(np.sqrt(np.mean(cross_track**2)))
            metrics["max_cross_track_rmse_m"] = max(metrics["max_cross_track_rmse_m"], rmse)
            metrics["max_alignment_fit_rmse_m"] = max(metrics["max_alignment_fit_rmse_m"], alignment_rmse)
            lap_rows.append({"lap": folder, "gps_coverage_pct": round(100*float(gps_valid.mean()), 3),
                             "cross_track_rmse_m": round(rmse, 3),
                             "alignment_fit_rmse_m": round(alignment_rmse, 3),
                             "alignment_direction": fit["direction"],
                             "alignment_mirrored": fit["mirrored"],
                             "alignment_scale": round(float(fit["scale"]), 6),
                             "feature_distance_m": result["feature_distance_m"],
                             "feature_means": result["feature_means"],
                             "ambiguous_overlap_distance_m": result["ambiguous_overlap_distance_m"]})
        comparison = {}
        candidate_means = {}
        for feature in FEATURES:
            d = mean_sums[feature]["weight"]
            candidate_means[feature] = {
                "mean_acceleration_mps2": round(mean_sums[feature]["acceleration"]/d, 4) if d else 0.0,
                "mean_deceleration_mps2": round(mean_sums[feature]["deceleration"]/d, 4) if d else 0.0,
                "mean_throttle_pct": round(mean_sums[feature]["throttle"]/d, 3) if d else 0.0,
                "mean_speed_kmh": round(mean_sums[feature]["speed"]/d, 3) if d else 0.0,
            }
            actual = aggregate[feature]
            if feature == "acceleration_performance":
                comparison[feature] = {
                    "reference_v178_m": None,
                    "candidate_v186_m": round(actual, 3),
                    "delta_m": None,
                    "delta_pct": None,
                    "reference_families_v178_unresolved": references[raw_circuit]["acceleration_reference_families_unresolved"],
                    "candidate_mean_acceleration_mps2": candidate_means[feature]["mean_acceleration_mps2"],
                    "candidate_mean_throttle_pct": candidate_means[feature]["mean_throttle_pct"],
                    "candidate_mean_speed_kmh": candidate_means[feature]["mean_speed_kmh"],
                    "comparison_status": "NOT_COMPARABLE_TO_SEPARATE_V178_FAMILIES",
                }
            else:
                reference = references[raw_circuit][feature]
                reference_distance = float(reference["distance_m"])
                comparison[feature] = {
                    "reference_v178_m": round(reference_distance, 3),
                    "candidate_v186_m": round(actual, 3),
                    "delta_m": round(actual-reference_distance, 3),
                    "delta_pct": round(100*(actual-reference_distance)/reference_distance, 2) if reference_distance else None,
                    "reference_mean_acceleration_mps2": reference.get("mean_acceleration_mps2", 0),
                    "candidate_mean_acceleration_mps2": candidate_means[feature]["mean_acceleration_mps2"],
                    "reference_mean_deceleration_mps2": reference.get("mean_deceleration_mps2", 0),
                    "candidate_mean_deceleration_mps2": candidate_means[feature]["mean_deceleration_mps2"],
                    "reference_mean_throttle_pct": reference.get("mean_throttle_pct", 0),
                    "candidate_mean_throttle_pct": candidate_means[feature]["mean_throttle_pct"],
                    "reference_mean_speed_kmh": reference.get("mean_speed_kmh", 0),
                    "candidate_mean_speed_kmh": candidate_means[feature]["mean_speed_kmh"],
                }
        results[raw_circuit] = {
            "aggregate_candidate_distance_m": {k: round(v, 3) for k, v in aggregate.items()},
            "aggregate_candidate_means": candidate_means,
            "comparison": comparison,
            "metrics": {k: round(v, 3) if isinstance(v, float) else v for k, v in metrics.items()},
            "laps": lap_rows,
        }
    return {
        "version": "V186 real-data replay",
        "overlap_policy": overlap_policy,
        "minimum_positive_acceleration_mps2": min_positive_acceleration_mps2,
        "medium_braking_min_mps2": medium_braking_min_mps2,
        "medium_braking_max_mps2": medium_braking_max_mps2,
        "alignment_method": alignment_method,
        "speed_filter": speed_filter,
        "source_geometry_sha256": "91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e",
        "source_v178_archive_sha256": "cf65f98ae2b3612ab066eace5baac57573531b94406449a5737bcf3a2f9a5d10",
        "input_v180_archive_sha256": "ef674f9e218d89845bc9dfd392f3c8ed910c118112145e555044b79fe98e575f",
        "source_archive_sha256": "cf65f98ae2b3612ab066eace5baac57573531b94406449a5737bcf3a2f9a5d10",
        "input_witness_telemetry_verified_against_source": True,
        "input_witness_verification_report": "V186/v186_witness_source_integrity.json",
        "results": results,
        "historical_reproduction_status": "NOT_YET_REPRODUCED",
        "pilot_seconds_calculated": False,
        "qualifications_started": False,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-root", type=Path, required=True)
    parser.add_argument("--repository-root", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--overlap-policy", choices=["preserve", "nearest_anchor", "out_first", "relaunch_first"], default="preserve")
    parser.add_argument("--min-positive-acceleration", type=float, default=0.0)
    parser.add_argument("--medium-braking-min", type=float, default=0.0)
    parser.add_argument("--medium-braking-max", type=float, default=None)
    parser.add_argument("--alignment-method", choices=["rigid_icp", "v137_similarity"], default="rigid_icp")
    parser.add_argument("--speed-filter", choices=["none", "median5"], default="none")
    args = parser.parse_args()
    try:
        result = audit(args.raw_root, args.repository_root, args.overlap_policy,
                       args.min_positive_acceleration, args.medium_braking_min, args.medium_braking_max, args.alignment_method, args.speed_filter)
        args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps({c: r["comparison"] for c, r in result["results"].items()}, indent=2))
    except Exception as exc:
        error = {"version": "V186 real-data replay", "status": "FAILED",
                 "error": repr(exc), "traceback": traceback.format_exc()}
        args.output.write_text(json.dumps(error, indent=2) + "\n", encoding="utf-8")
        print(error["traceback"])
        raise


if __name__ == "__main__":
    main()

# Replay runner aligned with the validated single acceleration feature.
