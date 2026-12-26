from __future__ import annotations

"""V193: diagnostic-only alignment of V192 full-lap GPS samples to V141 track centerlines.

No overtake is confirmed here. The output is a geometric diagnostic inventory
for circuits with a checked-in centerline; missing geometry remains explicit.
"""

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
from scipy.spatial import cKDTree

GPS_COORDINATE_SCALE_TO_METERS = 0.1
MIN_GPS_POINTS_FOR_DIAGNOSTIC = 20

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


def kabsch(source: np.ndarray, target: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    source_center = source.mean(axis=0)
    target_center = target.mean(axis=0)
    x, y = source - source_center, target - target_center
    u, _, vt = np.linalg.svd(x.T @ y)
    correction = np.eye(2)
    correction[-1, -1] = np.linalg.det(u @ vt)
    rotation = u @ correction @ vt
    return rotation, target_center - source_center @ rotation


def path_length(points: np.ndarray, *, closed: bool = False) -> float:
    if len(points) < 2:
        return 0.0
    length = float(np.linalg.norm(np.diff(points, axis=0), axis=1).sum())
    if closed:
        length += float(np.linalg.norm(points[-1] - points[0]))
    return length


def rigid_icp_diagnostics(gps_m: np.ndarray, centerline_m: np.ndarray) -> dict[str, float]:
    """Rigid multi-start ICP. Metrics are diagnostic only; there are no pass thresholds."""
    if len(gps_m) < MIN_GPS_POINTS_FOR_DIAGNOSTIC or len(centerline_m) < 100:
        raise ValueError("Insufficient GPS or centerline points")
    if not np.isfinite(gps_m).all() or not np.isfinite(centerline_m).all():
        raise ValueError("Coordinates must be finite")

    tree = cKDTree(centerline_m)
    best: tuple[float, np.ndarray, np.ndarray] | None = None
    for degrees in range(0, 360, 45):
        angle = np.deg2rad(degrees)
        initial_rotation = np.array([
            [np.cos(angle), -np.sin(angle)],
            [np.sin(angle), np.cos(angle)],
        ])
        transformed = (gps_m - gps_m.mean(axis=0)) @ initial_rotation + centerline_m.mean(axis=0)
        previous = float("inf")
        for _ in range(40):
            distances, nearest = tree.query(transformed, k=1)
            keep = distances <= np.quantile(distances, 0.85)
            rotation, translation = kabsch(gps_m[keep], centerline_m[nearest[keep]])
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
            best = (score, distances, nearest)

    assert best is not None
    _, distances, nearest = best
    centerline_count = len(centerline_m)
    unique = np.sort(np.unique(nearest))
    circular_gaps = np.diff(np.r_[unique, unique[0] + centerline_count])
    max_gap_pct = 100.0 * float(np.max(circular_gaps)) / centerline_count

    delta = np.diff(nearest)
    forward = np.mod(delta, centerline_count)
    backward = np.mod(-delta, centerline_count)
    forward_score = float(np.mean(forward <= centerline_count / 2))
    backward_score = float(np.mean(backward <= centerline_count / 2))
    if forward_score >= backward_score:
        signed_steps = np.where(forward <= centerline_count / 2, forward, forward - centerline_count)
        direction = "FORWARD"
        consistency = forward_score
    else:
        signed_steps = -np.where(backward <= centerline_count / 2, backward, backward - centerline_count)
        direction = "REVERSE"
        consistency = backward_score

    return {
        "alignment_rmse_m": round(float(np.sqrt(np.mean(distances**2))), 3),
        "median_distance_m": round(float(np.median(distances)), 3),
        "p95_distance_m": round(float(np.quantile(distances, 0.95)), 3),
        "unique_centerline_vertex_coverage_pct": round(100.0 * len(unique) / centerline_count, 3),
        "largest_unobserved_centerline_gap_pct": round(max_gap_pct, 3),
        "direction_consistency_pct": round(100.0 * consistency, 3),
        "signed_lap_progress_estimate": round(float(np.sum(signed_steps) / centerline_count), 4),
    }


def _collect_unique_driver_laps(v192: dict[str, Any]) -> dict[str, dict[tuple[int, int, int], dict[str, Any]]]:
    grouped: dict[str, dict[tuple[int, int, int], dict[str, Any]]] = {}
    for circuit in v192.get("circuits", []):
        target = str(circuit.get("target"))
        grouped[target] = {}
        for event in circuit.get("events", []):
            if event.get("status") != "FULL_LAP_SAMPLES_COLLECTED":
                continue
            session_key = int(event["candidate"]["session_key"])
            for driver, lap in event.get("driver_laps", {}).items():
                key = (session_key, int(driver), int(lap["lap_number"]))
                rows = event.get("location_samples_by_driver", {}).get(str(driver), [])
                positions = event.get("position_samples_by_driver", {}).get(str(driver), [])
                if key not in grouped[target]:
                    grouped[target][key] = {
                        "session_key": session_key,
                        "driver_number": int(driver),
                        "lap_number": int(lap["lap_number"]),
                        "lap_duration_s": float(lap["lap_duration_s"]),
                        "event_refs": [],
                        "location_samples": rows,
                        "position_sample_count": len(positions),
                    }
                grouped[target][key]["event_refs"].append({
                    "event_date": event["candidate"]["date"],
                    "other_driver_number": int(
                        event["candidate"]["overtaken_driver_number"]
                        if int(driver) == int(event["candidate"]["overtaking_driver_number"])
                        else event["candidate"]["overtaking_driver_number"]
                    ),
                })
    return grouped


def audit_full_lap_geometry(v192: dict[str, Any], geometry: dict[str, Any]) -> dict[str, Any]:
    track_by_name = {track["circuit"]: track for track in geometry.get("tracks", [])}
    unique_laps = _collect_unique_driver_laps(v192)
    circuit_rows = []
    lap_rows = []

    for circuit in v192.get("circuits", []):
        target = str(circuit.get("target"))
        geometry_name = CENTERLINE_MAP.get(target)
        track = track_by_name.get(geometry_name) if geometry_name else None
        lap_items = list(unique_laps.get(target, {}).values())
        if track is None:
            circuit_status = "NO_CENTERLINE_IN_V141"
        elif not lap_items:
            circuit_status = "NO_MATCHED_FULL_LAPS"
        else:
            circuit_status = "DIAGNOSTIC_ONLY"

        centerline = None
        centerline_length = None
        if track is not None:
            centerline = np.asarray(track["points"], dtype=float)
            centerline_length = path_length(centerline, closed=True)

        circuit_rows.append({
            "circuit": target,
            "v192_source_status": circuit.get("status"),
            "geometry_name": geometry_name,
            "geometry_points": int(track["point_count"]) if track else 0,
            "centerline_length_m": round(centerline_length, 3) if centerline_length else None,
            "unique_driver_lap_count": len(lap_items),
            "status": circuit_status,
        })

        for item in lap_items:
            rows = item["location_samples"]
            gps_raw = np.asarray([[float(row["x"]), float(row["y"])] for row in rows], dtype=float)
            gps_m = gps_raw * GPS_COORDINATE_SCALE_TO_METERS
            timestamps = [datetime.fromisoformat(str(row["date"]).replace("Z", "+00:00")) for row in rows]
            ordered = timestamps == sorted(timestamps)
            if not ordered:
                raise ValueError(f"Unordered GPS timestamps for {target}, driver {item['driver_number']}")
            gps_path = path_length(gps_m, closed=False)
            metrics = rigid_icp_diagnostics(gps_m, centerline) if centerline is not None else None
            lap_rows.append({
                "circuit": target,
                "geometry_name": geometry_name,
                "session_key": item["session_key"],
                "driver_number": item["driver_number"],
                "lap_number": item["lap_number"],
                "event_refs": item["event_refs"],
                "gps_sample_count": len(rows),
                "position_sample_count": item["position_sample_count"],
                "gps_timestamps_ordered": ordered,
                "gps_interpolated": False,
                "gps_coordinate_scale_to_meters": GPS_COORDINATE_SCALE_TO_METERS,
                "gps_open_path_length_m": round(gps_path, 3),
                "centerline_length_m": round(centerline_length, 3) if centerline_length else None,
                "gps_path_to_centerline_length_pct": (
                    round(100.0 * gps_path / centerline_length, 3)
                    if centerline_length else None
                ),
                "alignment": metrics,
                "status": "DIAGNOSTIC_ONLY" if metrics is not None else "NO_CENTERLINE_IN_V141",
            })

    status_counts = {
        status: sum(row["status"] == status for row in circuit_rows)
        for status in ("DIAGNOSTIC_ONLY", "NO_MATCHED_FULL_LAPS", "NO_CENTERLINE_IN_V141")
    }
    return {
        "schema": "V193_FULL_LAP_CENTERLINE_DIAGNOSTICS_V1",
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
            "interpolation": False,
            "classification_thresholds": None,
            "promotion_policy": "DIAGNOSTIC_ONLY; no overtake is confirmed by V193",
        },
        "summary": {
            "input_circuit_count": len(v192.get("circuits", [])),
            "circuits_with_centerline": len(track_by_name),
            "circuits_with_diagnostic_laps": sum(
                row["status"] == "DIAGNOSTIC_ONLY" for row in circuit_rows
            ),
            "unique_driver_laps": len(lap_rows),
            "lap_rows_with_alignment": sum(row["alignment"] is not None for row in lap_rows),
            "status_counts": status_counts,
        },
        "circuits": circuit_rows,
        "driver_laps": lap_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v192", type=Path, required=True)
    parser.add_argument("--geometry", type=Path, default=Path("V141/tumftm_track_centerlines_v141.json"))
    parser.add_argument("--output", type=Path, default=Path("V193/full_lap_centerline_diagnostics_v193.json"))
    args = parser.parse_args()
    v192 = json.loads(args.v192.read_text(encoding="utf-8"))
    geometry = json.loads(args.geometry.read_text(encoding="utf-8"))
    result = audit_full_lap_geometry(v192, geometry)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    for circuit in result["circuits"]:
        print(json.dumps(circuit, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
