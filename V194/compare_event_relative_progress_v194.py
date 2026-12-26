from __future__ import annotations

"""V194: compare both drivers' projected longitudinal positions at each V192 event.

This is a synchronized geometric diagnostic only. It does not confirm an
on-track pass and does not infer lateral position.
"""

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
from scipy.spatial import cKDTree

GPS_COORDINATE_SCALE_TO_METERS = 0.1
CENTERLINE_MAP = {
    "Abu Dhabi": "Abu Dhabi",
    "Australia": "Australie",
    "Austria": "Autriche",
    "Spain": "Espagne",
    "Brazil": "Brésil",
    "Canada": "Canada",
    "China": "Chine",
    "Japan": "Japon",
    "Mexico": "Mexique",
    "Netherlands": "Zandvoort",
    "United States Austin": "États-Unis (COTA)",
    "Italy Monza": "Monza",
}


def parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"Timestamp without timezone: {value}")
    return parsed


def kabsch(source: np.ndarray, target: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    source_center = source.mean(axis=0)
    target_center = target.mean(axis=0)
    x, y = source - source_center, target - target_center
    u, _, vt = np.linalg.svd(x.T @ y)
    correction = np.eye(2)
    correction[-1, -1] = np.linalg.det(u @ vt)
    rotation = u @ correction @ vt
    return rotation, target_center - source_center @ rotation


def align_and_project(gps_raw: np.ndarray, centerline: np.ndarray) -> dict[str, Any]:
    """Rigid multi-start ICP and nearest-centerline longitudinal projection."""
    if len(gps_raw) < 20 or len(centerline) < 100:
        raise ValueError("Insufficient GPS or centerline points")
    gps_m = np.asarray(gps_raw, dtype=float) * GPS_COORDINATE_SCALE_TO_METERS
    centerline = np.asarray(centerline, dtype=float)
    if not np.isfinite(gps_m).all() or not np.isfinite(centerline).all():
        raise ValueError("Coordinates must be finite")

    tree = cKDTree(centerline)
    best = None
    for degrees in range(0, 360, 45):
        angle = np.deg2rad(degrees)
        initial = np.array([
            [np.cos(angle), -np.sin(angle)],
            [np.sin(angle), np.cos(angle)],
        ])
        transformed = (gps_m - gps_m.mean(axis=0)) @ initial + centerline.mean(axis=0)
        previous = float("inf")
        for _ in range(40):
            distances, nearest = tree.query(transformed, k=1)
            keep = distances <= np.quantile(distances, 0.85)
            rotation, translation = kabsch(gps_m[keep], centerline[nearest[keep]])
            transformed = gps_m @ rotation + translation
            distances, _ = tree.query(transformed, k=1)
            trimmed = np.sort(distances)[:max(5, int(0.85 * len(distances)))]
            rmse = float(np.sqrt(np.mean(trimmed**2)))
            if abs(previous - rmse) < 1e-6:
                break
            previous = rmse
        distances, nearest = tree.query(transformed, k=1)
        trimmed = np.sort(distances)[:max(5, int(0.85 * len(distances)))]
        score = float(np.sqrt(np.mean(trimmed**2)))
        if best is None or score < best[0]:
            best = (score, transformed.copy(), distances.copy(), nearest.copy())

    assert best is not None
    _, transformed, _, _ = best

    # Project onto line segments, not only centerline vertices. This avoids
    # quantizing progress to the roughly 5 m spacing between stored vertices.
    segment_starts = centerline
    segment_ends = np.roll(centerline, -1, axis=0)
    segment_vectors = segment_ends - segment_starts
    segment_lengths = np.linalg.norm(segment_vectors, axis=1)
    cumulative = np.r_[0.0, np.cumsum(segment_lengths[:-1])]
    track_length = float(segment_lengths.sum())
    midpoint_tree = cKDTree((segment_starts + segment_ends) / 2.0)
    candidate_count = min(12, len(centerline))
    _, candidates = midpoint_tree.query(transformed, k=candidate_count)
    if candidate_count == 1:
        candidates = candidates[:, None]

    progress_raw = np.empty(len(transformed), dtype=float)
    distances = np.empty(len(transformed), dtype=float)
    for row_index, point in enumerate(transformed):
        best_distance = float("inf")
        best_progress = 0.0
        for segment_index in np.atleast_1d(candidates[row_index]):
            vector = segment_vectors[int(segment_index)]
            denominator = float(np.dot(vector, vector))
            fraction = 0.0 if denominator == 0 else float(
                np.clip(np.dot(point - segment_starts[int(segment_index)], vector) / denominator, 0.0, 1.0)
            )
            projected = segment_starts[int(segment_index)] + fraction * vector
            distance = float(np.linalg.norm(point - projected))
            if distance < best_distance:
                best_distance = distance
                best_progress = float(cumulative[int(segment_index)] + fraction * segment_lengths[int(segment_index)])
        distances[row_index] = best_distance
        progress_raw[row_index] = best_progress

    delta = np.diff(progress_raw)
    forward = np.mod(delta, track_length)
    backward = np.mod(-delta, track_length)
    forward_score = float(np.mean(forward <= track_length / 2))
    backward_score = float(np.mean(backward <= track_length / 2))
    direction = "FORWARD" if forward_score >= backward_score else "REVERSE"
    if direction == "FORWARD":
        progress = np.mod(progress_raw, track_length)
        consistency = forward_score
    else:
        progress = np.mod(-progress_raw, track_length)
        consistency = backward_score

    return {
        "progress_m": progress,
        "distance_to_centerline_m": distances,
        "track_length_m": track_length,
        "alignment_rmse_m": float(np.sqrt(np.mean(distances**2))),
        "direction": direction,
        "direction_consistency_pct": 100.0 * consistency,
        "transformed_points_m": transformed,
    }


def _nearest_sample(projected: dict[str, Any], rows: list[dict[str, Any]], event_time: datetime) -> dict[str, Any]:
    timestamps = [parse_time(str(row["date"])) for row in rows]
    index = min(range(len(timestamps)), key=lambda i: abs((timestamps[i] - event_time).total_seconds()))
    return {
        "sample_timestamp": timestamps[index].isoformat(),
        "sample_offset_from_event_s": round((timestamps[index] - event_time).total_seconds(), 6),
        "track_progress_m": round(float(projected["progress_m"][index]), 3),
        "distance_to_centerline_m": round(float(projected["distance_to_centerline_m"][index]), 3),
        "alignment_rmse_m": round(float(projected["alignment_rmse_m"]), 3),
        "direction": projected["direction"],
        "direction_consistency_pct": round(float(projected["direction_consistency_pct"]), 3),
    }


def compare_event_progress(v192: dict[str, Any], geometry: dict[str, Any]) -> dict[str, Any]:
    tracks = {track["circuit"]: np.asarray(track["points"], dtype=float)
              for track in geometry.get("tracks", [])}
    projection_cache: dict[tuple[int, int, int], dict[str, Any]] = {}
    circuit_rows = []
    event_rows = []

    for circuit in v192.get("circuits", []):
        target = str(circuit.get("target"))
        geometry_name = CENTERLINE_MAP.get(target)
        centerline = tracks.get(geometry_name) if geometry_name else None
        circuit_events = circuit.get("events", [])
        if centerline is None:
            circuit_status = "NO_CENTERLINE_IN_V141"
        elif not circuit_events:
            circuit_status = "NO_EVENTS_OR_NO_SOURCE_SESSION"
        else:
            circuit_status = "EVENTS_RETAINED"

        circuit_rows.append({
            "circuit": target,
            "geometry_name": geometry_name,
            "source_status": circuit.get("status"),
            "event_count": len(circuit_events),
            "status": circuit_status,
        })

        for event in circuit_events:
            candidate = event["candidate"]
            event_date = str(candidate["date"])
            event_time = parse_time(event_date)
            attacker = int(candidate["overtaking_driver_number"])
            defender = int(candidate["overtaken_driver_number"])
            base = {
                "circuit": target,
                "event_date": event_date,
                "session_key": int(candidate["session_key"]),
                "attacker_driver_number": attacker,
                "defender_driver_number": defender,
                "source_position_after": candidate.get("position"),
                "source_event_type": "OPENF1_CANDIDATE_NOT_CONFIRMED",
                "lateral_position_available": False,
                "pass_confirmed": False,
            }
            if centerline is None:
                event_rows.append({**base, "status": "NO_CENTERLINE_IN_V141"})
                continue
            if event.get("status") != "FULL_LAP_SAMPLES_COLLECTED":
                event_rows.append({
                    **base,
                    "status": event.get("status", "NO_FULL_LAP_EVIDENCE"),
                    "missing_driver_numbers": event.get("missing_driver_numbers", []),
                })
                continue

            samples_by_driver = event["location_samples_by_driver"]
            lap_meta = event["driver_laps"]
            driver_results = {}
            missing = []
            for driver in (attacker, defender):
                driver_key = str(driver)
                rows = samples_by_driver.get(driver_key, [])
                lap = lap_meta.get(driver_key)
                if not rows or not lap:
                    missing.append(driver)
                    continue
                cache_key = (
                    int(candidate["session_key"]),
                    driver,
                    int(lap["lap_number"]),
                )
                if cache_key not in projection_cache:
                    ordered_times = [parse_time(str(row["date"])) for row in rows]
                    if ordered_times != sorted(ordered_times):
                        raise ValueError(f"Unordered GPS samples: {target}, driver {driver}")
                    gps_raw = np.asarray([[float(row["x"]), float(row["y"])] for row in rows])
                    projection_cache[cache_key] = align_and_project(gps_raw, centerline)
                sample = _nearest_sample(projection_cache[cache_key], rows, event_time)
                driver_results[driver_key] = {
                    "lap_number": int(lap["lap_number"]),
                    "event_offset_from_lap_start_s": lap["event_offset_from_lap_start_s"],
                    "position_feed_sample_count": len(event.get("position_samples_by_driver", {}).get(driver_key, [])),
                    **sample,
                }
            if missing:
                event_rows.append({**base, "status": "INCOMPLETE_DRIVER_PROJECTION", "missing_driver_numbers": missing})
                continue

            a = driver_results[str(attacker)]
            d = driver_results[str(defender)]
            track_length = projection_cache[(
                int(candidate["session_key"]), attacker, int(a["lap_number"])
            )]["track_length_m"]
            raw_delta = a["track_progress_m"] - d["track_progress_m"]
            signed_delta = (raw_delta + track_length / 2) % track_length - track_length / 2
            event_rows.append({
                **base,
                "status": "LONGITUDINAL_POSITION_DIAGNOSTIC_ONLY",
                "track_length_m": round(track_length, 3),
                "attacker": a,
                "defender": d,
                "lap_number_difference_attacker_minus_defender": a["lap_number"] - d["lap_number"],
                "sample_timestamp_difference_s_attacker_minus_defender": round(
                    (parse_time(a["sample_timestamp"]) - parse_time(d["sample_timestamp"])).total_seconds(), 6
                ),
                "attacker_minus_defender_signed_circular_progress_m": round(signed_delta, 3),
                "lateral_position_available": False,
                "pass_confirmed": False,
            })

    status_counts = {}
    for row in event_rows:
        status_counts[row["status"]] = status_counts.get(row["status"], 0) + 1
    return {
        "schema": "V194_EVENT_RELATIVE_PROGRESS_DIAGNOSTICS_V1",
        "sources": {
            "v192_workflow_run_id": 51929022085,
            "v192_artifact_id": 17905391329,
            "geometry_source": geometry.get("source"),
            "geometry_source_commit": geometry.get("source_commit"),
            "geometry_license": geometry.get("license"),
            "geometry_attribution": geometry.get("attribution"),
        },
        "method": {
            "alignment": "multi-start rigid 2D ICP, rotation and translation only",
            "gps_coordinate_scale_to_meters": GPS_COORDINATE_SCALE_TO_METERS,
            "event_sample_selection": "nearest recorded GPS sample to source event timestamp; no interpolation",
            "relative_progress": "signed shortest circular difference along the centerline",
            "classification_thresholds": None,
            "promotion_policy": "LONGITUDINAL_POSITION_DIAGNOSTIC_ONLY; pass_confirmed is always false",
        },
        "summary": {
            "circuits": len(circuit_rows),
            "candidate_events": len(event_rows),
            "status_counts": status_counts,
            "unique_driver_lap_projections": len(projection_cache),
            "confirmed_passes": 0,
        },
        "circuits": circuit_rows,
        "events": event_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v192", type=Path, required=True)
    parser.add_argument("--geometry", type=Path, default=Path("V141/tumftm_track_centerlines_v141.json"))
    parser.add_argument("--output", type=Path, default=Path("V194/event_relative_progress_v194.json"))
    args = parser.parse_args()
    v192 = json.loads(args.v192.read_text(encoding="utf-8"))
    geometry = json.loads(args.geometry.read_text(encoding="utf-8"))
    result = compare_event_progress(v192, geometry)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
