from __future__ import annotations

"""V202: compare independent and shared rigid GPS alignment for driver pairs.

A single rigid transform is fitted to both drivers' raw GPS point clouds for
one event/session. The transform is shared, preserving their relative XY
geometry. Longitudinal direction and signed lateral offsets are then computed
per driver. This remains diagnostic-only: no interpolation, thresholds, or
pass confirmation.
"""

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
from scipy.spatial import cKDTree

from V194.compare_event_relative_progress_v194 import CENTERLINE_MAP, align_and_project, parse_time
from V201.audit_gps_lateral_offsets_v201 import audit_lateral_offsets


def project_lap_points(
    transformed_points: np.ndarray,
    centerline: np.ndarray,
) -> dict[str, Any]:
    """Project an already aligned ordered lap onto centerline segments."""
    points = np.asarray(transformed_points, dtype=float)
    line = np.asarray(centerline, dtype=float)
    if points.ndim != 2 or points.shape[1] != 2 or len(points) < 2:
        raise ValueError("transformed_points must contain at least two XY points")
    if line.ndim != 2 or line.shape[1] != 2 or len(line) < 3:
        raise ValueError("centerline must contain at least three XY points")
    if not np.isfinite(points).all() or not np.isfinite(line).all():
        raise ValueError("coordinates must be finite")

    starts = line
    vectors = np.roll(line, -1, axis=0) - starts
    lengths = np.linalg.norm(vectors, axis=1)
    lengths_sq = lengths**2
    cumulative = np.r_[0.0, np.cumsum(lengths[:-1])]
    track_length = float(lengths.sum())
    midpoint_tree = cKDTree(starts + vectors / 2.0)
    candidate_count = min(12, len(line))
    _, candidates = midpoint_tree.query(points, k=candidate_count)
    if candidate_count == 1:
        candidates = candidates[:, None]

    raw_progress = np.empty(len(points), dtype=float)
    distances = np.empty(len(points), dtype=float)
    lateral_raw = np.empty(len(points), dtype=float)
    for row_index, point in enumerate(points):
        best_distance_sq = float("inf")
        best_progress = 0.0
        best_lateral = 0.0
        for segment_index in np.atleast_1d(candidates[row_index]):
            idx = int(segment_index)
            denominator = float(lengths_sq[idx])
            if denominator <= 0:
                continue
            vector = vectors[idx]
            fraction = float(np.clip(np.dot(point - starts[idx], vector) / denominator, 0.0, 1.0))
            projected = starts[idx] + fraction * vector
            delta = point - projected
            distance_sq = float(np.dot(delta, delta))
            if distance_sq < best_distance_sq:
                best_distance_sq = distance_sq
                best_progress = float(cumulative[idx] + fraction * lengths[idx])
                best_lateral = float(vector[0] * delta[1] - vector[1] * delta[0]) / float(np.sqrt(denominator))
        if best_distance_sq == float("inf"):
            raise ValueError("centerline has no non-degenerate segment")
        raw_progress[row_index] = best_progress
        distances[row_index] = float(np.sqrt(best_distance_sq))
        lateral_raw[row_index] = best_lateral

    delta = np.diff(raw_progress)
    forward = np.mod(delta, track_length)
    backward = np.mod(-delta, track_length)
    forward_score = float(np.mean(forward <= track_length / 2.0))
    backward_score = float(np.mean(backward <= track_length / 2.0))
    direction = "FORWARD" if forward_score >= backward_score else "REVERSE"
    if direction == "FORWARD":
        progress = np.mod(raw_progress, track_length)
        lateral = lateral_raw
        consistency = forward_score
    else:
        progress = np.mod(-raw_progress, track_length)
        lateral = -lateral_raw
        consistency = backward_score
    return {
        "progress_m": progress,
        "lateral_m": lateral,
        "distance_to_centerline_m": distances,
        "track_length_m": track_length,
        "direction": direction,
        "direction_consistency_pct": 100.0 * consistency,
        "rmse_m": float(np.sqrt(np.mean(distances**2))),
    }


def _sample_record(
    stamp: datetime,
    candidate_time: datetime,
    a: dict[str, Any],
    d: dict[str, Any],
    a_index: int,
    d_index: int,
) -> dict[str, Any]:
    a_lat = float(a["lateral_m"][a_index])
    d_lat = float(d["lateral_m"][d_index])
    raw_gap = float(a["progress_m"][a_index] - d["progress_m"][d_index])
    length = float(a["track_length_m"])
    gap = (raw_gap + length / 2.0) % length - length / 2.0
    relation = (
        "OPPOSITE_CENTERLINE_SIDES" if a_lat * d_lat < 0
        else "SAME_CENTERLINE_SIDE" if a_lat * d_lat > 0
        else "ONE_OR_BOTH_ON_CENTERLINE"
    )
    return {
        "timestamp": stamp.isoformat(),
        "seconds_from_candidate_event": round((stamp - candidate_time).total_seconds(), 6),
        "attacker_lateral_offset_m": round(a_lat, 3),
        "defender_lateral_offset_m": round(d_lat, 3),
        "attacker_minus_defender_lateral_m": round(a_lat - d_lat, 3),
        "absolute_lateral_difference_m": round(abs(a_lat - d_lat), 3),
        "longitudinal_gap_m": round(gap, 3),
        "centerline_side_relation": relation,
    }


def audit_joint_alignment(
    v192: dict[str, Any],
    geometry: dict[str, Any],
    independent_v201: dict[str, Any],
) -> dict[str, Any]:
    tracks = {
        str(track["circuit"]): np.asarray(track["points"], dtype=float)
        for track in geometry.get("tracks", [])
    }
    independent = {}
    for event in independent_v201.get("events", []):
        key = (
            int(event.get("session_key", -1)),
            str(event.get("event_date")),
            int(event.get("attacker_driver_number", -1)),
            int(event.get("defender_driver_number", -1)),
        )
        independent[key] = event

    circuit_rows, event_rows = [], []
    for circuit in v192.get("circuits", []):
        target = str(circuit.get("target"))
        geometry_name = CENTERLINE_MAP.get(target)
        centerline = tracks.get(geometry_name) if geometry_name else None
        events = circuit.get("events", [])
        circuit_rows.append({
            "circuit": target,
            "geometry_name": geometry_name,
            "geometry_available": centerline is not None,
            "candidate_event_count": len(events),
        })
        for event in events:
            candidate = event["candidate"]
            attacker = int(candidate["overtaking_driver_number"])
            defender = int(candidate["overtaken_driver_number"])
            event_time = parse_time(str(candidate["date"]))
            key = (int(candidate["session_key"]), str(candidate["date"]), attacker, defender)
            base = {
                "circuit": target,
                "session_key": key[0],
                "event_date": key[1],
                "attacker_driver_number": attacker,
                "defender_driver_number": defender,
                "source_status": event.get("status"),
                "pass_confirmed": False,
            }
            if centerline is None:
                event_rows.append({**base, "status": "NO_CENTERLINE_IN_V141"})
                continue
            if event.get("status") != "FULL_LAP_SAMPLES_COLLECTED":
                event_rows.append({**base, "status": event.get("status", "NO_FULL_LAP_EVIDENCE")})
                continue

            rows_by_driver = {
                driver: event.get("location_samples_by_driver", {}).get(str(driver), [])
                for driver in (attacker, defender)
            }
            if any(not rows_by_driver[driver] for driver in (attacker, defender)):
                event_rows.append({**base, "status": "MISSING_DRIVER_GPS"})
                continue
            stamps_by_driver = {
                driver: [parse_time(str(row["date"])) for row in rows_by_driver[driver]]
                for driver in (attacker, defender)
            }
            for driver, stamps in stamps_by_driver.items():
                if stamps != sorted(stamps) or len(stamps) != len(set(stamps)):
                    raise ValueError(f"GPS timestamps are unordered or duplicated: {target}, driver {driver}")
            raw_by_driver = {
                driver: np.asarray([[float(row["x"]), float(row["y"])] for row in rows_by_driver[driver]], dtype=float)
                for driver in (attacker, defender)
            }
            lengths = {driver: len(raw_by_driver[driver]) for driver in (attacker, defender)}
            joint_raw = np.vstack([raw_by_driver[attacker], raw_by_driver[defender]])
            joint_fit = align_and_project(joint_raw, centerline)
            transformed = joint_fit["transformed_points_m"]
            split = lengths[attacker]
            projected_a = project_lap_points(transformed[:split], centerline)
            projected_d = project_lap_points(transformed[split:], centerline)
            if abs(projected_a["track_length_m"] - projected_d["track_length_m"]) > 1e-6:
                raise ValueError(f"Shared centerline length mismatch: {target}")
            map_a = {stamp: i for i, stamp in enumerate(stamps_by_driver[attacker])}
            map_d = {stamp: i for i, stamp in enumerate(stamps_by_driver[defender])}
            common = sorted(set(map_a) & set(map_d))
            if not common:
                event_rows.append({**base, "status": "NO_EXACT_COMMON_GPS_TIMESTAMPS"})
                continue

            nearest = min(common, key=lambda stamp: abs((stamp - event_time).total_seconds()))
            before_times = [stamp for stamp in common if stamp <= event_time]
            after_times = [stamp for stamp in common if stamp >= event_time]
            nearest_record = _sample_record(
                nearest, event_time, projected_a, projected_d, map_a[nearest], map_d[nearest]
            )
            before_record = (
                _sample_record(before_times[-1], event_time, projected_a, projected_d,
                               map_a[before_times[-1]], map_d[before_times[-1]])
                if before_times else None
            )
            after_record = (
                _sample_record(after_times[0], event_time, projected_a, projected_d,
                               map_a[after_times[0]], map_d[after_times[0]])
                if after_times else None
            )
            independent_row = independent.get(key, {})
            independent_sample = independent_row.get("event_centered_sample")
            event_rows.append({
                **base,
                "status": "JOINT_ALIGNMENT_COMPUTED",
                "common_exact_gps_timestamp_count": len(common),
                "shared_alignment_rmse_m": round(float(joint_fit["alignment_rmse_m"]), 3),
                "driver_direction": {
                    str(attacker): projected_a["direction"],
                    str(defender): projected_d["direction"],
                },
                "driver_direction_consistency_pct": {
                    str(attacker): round(projected_a["direction_consistency_pct"], 3),
                    str(defender): round(projected_d["direction_consistency_pct"], 3),
                },
                "driver_rmse_m_after_shared_transform": {
                    str(attacker): round(projected_a["rmse_m"], 3),
                    str(defender): round(projected_d["rmse_m"], 3),
                },
                "event_centered_sample": nearest_record,
                "gps_sample_before_or_at_event": before_record,
                "gps_sample_after_or_at_event": after_record,
                "independent_alignment_comparison": {
                    "available": independent_sample is not None,
                    "independent_absolute_lateral_difference_m": (
                        abs(float(independent_sample["attacker_minus_defender_lateral_m"]))
                        if independent_sample and independent_sample.get("attacker_minus_defender_lateral_m") is not None
                        else None
                    ),
                    "shared_absolute_lateral_difference_m": nearest_record["absolute_lateral_difference_m"],
                    "absolute_difference_delta_shared_minus_independent_m": (
                        round(
                            nearest_record["absolute_lateral_difference_m"]
                            - abs(float(independent_sample["attacker_minus_defender_lateral_m"])),
                            3,
                        ) if independent_sample else None
                    ),
                },
                "pass_confirmed": False,
            })

    status_counts: dict[str, int] = {}
    centered_counts = {
        "opposite_centerline_sides": 0,
        "same_centerline_side": 0,
        "one_or_both_on_centerline": 0,
    }
    shared_abs_diffs, independent_abs_diffs, shared_rmses = [], [], []
    for row in event_rows:
        status = str(row["status"])
        status_counts[status] = status_counts.get(status, 0) + 1
        sample = row.get("event_centered_sample")
        if sample:
            relation = sample["centerline_side_relation"]
            key = {
                "OPPOSITE_CENTERLINE_SIDES": "opposite_centerline_sides",
                "SAME_CENTERLINE_SIDE": "same_centerline_side",
                "ONE_OR_BOTH_ON_CENTERLINE": "one_or_both_on_centerline",
            }[relation]
            centered_counts[key] += 1
            shared_abs_diffs.append(float(sample["absolute_lateral_difference_m"]))
            shared_rmses.append(float(row["shared_alignment_rmse_m"]))
            comparison = row["independent_alignment_comparison"]
            if comparison["available"]:
                independent_abs_diffs.append(float(comparison["independent_absolute_lateral_difference_m"]))

    def stats(values: list[float]) -> dict[str, Any]:
        if not values:
            return {"count": 0, "median_m": None, "max_m": None}
        ordered = sorted(values)
        return {
            "count": len(values),
            "median_m": round(float(np.median(ordered)), 3),
            "max_m": round(max(ordered), 3),
        }

    return {
        "schema": "V202_SHARED_GPS_ALIGNMENT_DIAGNOSTIC_V1",
        "source_schema": v192.get("schema"),
        "independent_source_schema": independent_v201.get("schema"),
        "geometry_source": geometry.get("source"),
        "geometry_source_commit": geometry.get("source_commit"),
        "method": {
            "alignment": "one rigid ICP transform fitted to the combined raw GPS points of both drivers for each candidate event",
            "relative_geometry": "same rotation and translation applied to both drivers; preserves pairwise XY differences",
            "projection": "each driver's ordered transformed samples projected separately onto the common centerline",
            "gps_pairing": "exact common timestamps only",
            "gps_interpolation": False,
            "thresholds": None,
            "promotion_policy": "DIAGNOSTIC_ONLY; pass_confirmed is always false",
        },
        "summary": {
            "candidate_events": len(event_rows),
            "status_counts": status_counts,
            "events_with_shared_alignment": sum(row.get("status") == "JOINT_ALIGNMENT_COMPUTED" for row in event_rows),
            "event_centered_side_relation_counts": centered_counts,
            "shared_absolute_lateral_difference_m": stats(shared_abs_diffs),
            "independent_absolute_lateral_difference_m": stats(independent_abs_diffs),
            "shared_alignment_rmse_m": stats(shared_rmses),
            "confirmed_passes": 0,
        },
        "circuits": circuit_rows,
        "events": event_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v192", type=Path, required=True)
    parser.add_argument("--v201", type=Path, required=True)
    parser.add_argument("--geometry", type=Path, default=Path("V141/tumftm_track_centerlines_v141.json"))
    parser.add_argument("--output", type=Path, default=Path("V202/gps_joint_alignment_v202.json"))
    args = parser.parse_args()
    v192 = json.loads(args.v192.read_text(encoding="utf-8"))
    v201 = json.loads(args.v201.read_text(encoding="utf-8"))
    geometry = json.loads(args.geometry.read_text(encoding="utf-8"))
    result = audit_joint_alignment(v192, geometry, v201)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
