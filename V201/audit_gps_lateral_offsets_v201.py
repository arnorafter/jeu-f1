from __future__ import annotations

"""V201: diagnostic signed lateral offsets for exact common GPS timestamps.

This measures each car's signed offset from an existing circuit centerline.
It is not a track-width model, a wheel-to-wheel distance, or pass confirmation.
No GPS interpolation, spatial threshold, or sporting rule is introduced.
"""

import argparse
import json
from datetime import datetime
from pathlib import Path
from statistics import median
from typing import Any

import numpy as np
from scipy.spatial import cKDTree

from V194.compare_event_relative_progress_v194 import (
    CENTERLINE_MAP,
    align_and_project,
    parse_time,
)


def signed_lateral_offsets(
    transformed_points: np.ndarray,
    centerline: np.ndarray,
    direction: str,
) -> np.ndarray:
    """Return signed cross-track offsets; positive is left of travel direction."""
    points = np.asarray(transformed_points, dtype=float)
    line = np.asarray(centerline, dtype=float)
    if points.ndim != 2 or points.shape[1] != 2 or len(points) == 0:
        raise ValueError("transformed_points must be a non-empty Nx2 array")
    if line.ndim != 2 or line.shape[1] != 2 or len(line) < 3:
        raise ValueError("centerline must be an Nx2 array with at least 3 points")
    if not np.isfinite(points).all() or not np.isfinite(line).all():
        raise ValueError("coordinates must be finite")
    if direction not in {"FORWARD", "REVERSE"}:
        raise ValueError(f"unknown direction: {direction}")

    starts = line
    vectors = np.roll(line, -1, axis=0) - starts
    lengths_sq = np.einsum("ij,ij->i", vectors, vectors)
    midpoint_tree = cKDTree(starts + vectors / 2.0)
    candidate_count = min(12, len(line))
    _, candidates = midpoint_tree.query(points, k=candidate_count)
    if candidate_count == 1:
        candidates = candidates[:, None]

    result = np.empty(len(points), dtype=float)
    direction_sign = 1.0 if direction == "FORWARD" else -1.0
    for row_index, point in enumerate(points):
        best_distance_sq = float("inf")
        best_signed = 0.0
        for segment_index in np.atleast_1d(candidates[row_index]):
            idx = int(segment_index)
            vector = vectors[idx]
            denominator = float(lengths_sq[idx])
            if denominator <= 0:
                continue
            fraction = float(np.clip(np.dot(point - starts[idx], vector) / denominator, 0.0, 1.0))
            projected = starts[idx] + fraction * vector
            delta = point - projected
            distance_sq = float(np.dot(delta, delta))
            if distance_sq < best_distance_sq:
                cross = float(vector[0] * delta[1] - vector[1] * delta[0])
                best_signed = direction_sign * cross / float(np.sqrt(denominator))
                best_distance_sq = distance_sq
        if best_distance_sq == float("inf"):
            raise ValueError("centerline contains no usable segment")
        result[row_index] = best_signed
    return result


def _distribution(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"count": 0, "min_m": None, "median_m": None, "max_m": None}
    return {
        "count": len(values),
        "min_m": round(min(values), 3),
        "median_m": round(float(median(values)), 3),
        "max_m": round(max(values), 3),
    }


def _ordered_unique_timestamps(rows: list[dict[str, Any]], circuit: str, driver: int) -> list[datetime]:
    stamps = [parse_time(str(row["date"])) for row in rows]
    if stamps != sorted(stamps):
        raise ValueError(f"Unordered GPS samples: {circuit}, driver {driver}")
    if len(stamps) != len(set(stamps)):
        raise ValueError(f"Duplicate GPS timestamps: {circuit}, driver {driver}")
    return stamps


def audit_lateral_offsets(v192: dict[str, Any], geometry: dict[str, Any]) -> dict[str, Any]:
    tracks = {
        str(track["circuit"]): np.asarray(track["points"], dtype=float)
        for track in geometry.get("tracks", [])
    }
    circuit_rows: list[dict[str, Any]] = []
    event_rows: list[dict[str, Any]] = []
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
            base = {
                "circuit": target,
                "session_key": int(candidate["session_key"]),
                "event_date": str(candidate["date"]),
                "attacker_driver_number": attacker,
                "defender_driver_number": defender,
                "source_status": event.get("status"),
                "pass_confirmed": False,
            }
            if centerline is None:
                event_rows.append({**base, "status": "NO_CENTERLINE_IN_V141", "samples": []})
                continue
            if event.get("status") != "FULL_LAP_SAMPLES_COLLECTED":
                event_rows.append({
                    **base,
                    "status": event.get("status", "NO_FULL_LAP_EVIDENCE"),
                    "samples": [],
                })
                continue

            projected: dict[int, dict[str, Any]] = {}
            timestamp_maps: dict[int, dict[datetime, int]] = {}
            failed = None
            for driver in (attacker, defender):
                rows = event.get("location_samples_by_driver", {}).get(str(driver), [])
                if not rows:
                    failed = f"MISSING_GPS_FOR_DRIVER_{driver}"
                    break
                stamps = _ordered_unique_timestamps(rows, target, driver)
                raw = np.asarray([[float(row["x"]), float(row["y"])] for row in rows], dtype=float)
                fit = align_and_project(raw, centerline)
                lateral = signed_lateral_offsets(
                    fit["transformed_points_m"], centerline, str(fit["direction"])
                )
                projected[driver] = {
                    "timestamps": stamps,
                    "progress_m": np.asarray(fit["progress_m"], dtype=float),
                    "lateral_m": lateral,
                    "direction": str(fit["direction"]),
                    "direction_consistency_pct": float(fit["direction_consistency_pct"]),
                    "alignment_rmse_m": float(fit["alignment_rmse_m"]),
                    "track_length_m": float(fit["track_length_m"]),
                }
                timestamp_maps[driver] = {stamp: index for index, stamp in enumerate(stamps)}
            if failed:
                event_rows.append({**base, "status": failed, "samples": []})
                continue

            common = sorted(set(timestamp_maps[attacker]) & set(timestamp_maps[defender]))
            if not common:
                event_rows.append({**base, "status": "NO_EXACT_COMMON_GPS_TIMESTAMPS", "samples": []})
                continue
            a, d = projected[attacker], projected[defender]
            track_length = float(a["track_length_m"])
            if abs(track_length - float(d["track_length_m"])) > 1e-6:
                raise ValueError(f"Centerline length mismatch for {target}")
            samples = []
            opposite = same_side = zero_side = 0
            longitudinal_gaps = []
            lateral_separations = []

            def make_sample(stamp: datetime) -> dict[str, Any]:
                ai, di = timestamp_maps[attacker][stamp], timestamp_maps[defender][stamp]
                a_lat = float(a["lateral_m"][ai])
                d_lat = float(d["lateral_m"][di])
                lateral_delta = a_lat - d_lat
                raw_gap = float(a["progress_m"][ai] - d["progress_m"][di])
                longitudinal_gap = (raw_gap + track_length / 2.0) % track_length - track_length / 2.0
                if a_lat * d_lat < 0:
                    relation = "OPPOSITE_CENTERLINE_SIDES"
                elif a_lat * d_lat > 0:
                    relation = "SAME_CENTERLINE_SIDE"
                else:
                    relation = "ONE_OR_BOTH_ON_CENTERLINE"
                return {
                    "timestamp": stamp.isoformat(),
                    "seconds_from_candidate_event": round((stamp - parse_time(str(candidate["date"]))).total_seconds(), 6),
                    "attacker_lateral_offset_m": round(a_lat, 3),
                    "defender_lateral_offset_m": round(d_lat, 3),
                    "attacker_minus_defender_lateral_m": round(lateral_delta, 3),
                    "longitudinal_gap_m": round(longitudinal_gap, 3),
                    "centerline_side_relation": relation,
                }

            for stamp in common:
                sample = make_sample(stamp)
                relation = sample["centerline_side_relation"]
                if relation == "OPPOSITE_CENTERLINE_SIDES":
                    opposite += 1
                elif relation == "SAME_CENTERLINE_SIDE":
                    same_side += 1
                else:
                    zero_side += 1
                longitudinal_gaps.append(float(sample["longitudinal_gap_m"]))
                lateral_separations.append(float(sample["attacker_minus_defender_lateral_m"]))
                samples.append(sample)

            event_time = parse_time(str(candidate["date"]))
            before_times = [stamp for stamp in common if stamp <= event_time]
            after_times = [stamp for stamp in common if stamp >= event_time]
            nearest_stamp = min(common, key=lambda stamp: abs((stamp - event_time).total_seconds()))
            event_centered = make_sample(nearest_stamp)
            before_sample = make_sample(before_times[-1]) if before_times else None
            after_sample = make_sample(after_times[0]) if after_times else None
            centered_relation = event_centered["centerline_side_relation"]
            event_rows.append({
                **base,
                "status": "SIGNED_LATERAL_OFFSETS_COMPUTED",
                "common_exact_gps_timestamp_count": len(common),
                "direction_by_driver": {
                    str(attacker): a["direction"],
                    str(defender): d["direction"],
                },
                "direction_consistency_pct_by_driver": {
                    str(attacker): round(a["direction_consistency_pct"], 3),
                    str(defender): round(d["direction_consistency_pct"], 3),
                },
                "alignment_rmse_m_by_driver": {
                    str(attacker): round(a["alignment_rmse_m"], 3),
                    str(defender): round(d["alignment_rmse_m"], 3),
                },
                "event_centered_sample": event_centered,
                "gps_sample_before_or_at_event": before_sample,
                "gps_sample_after_or_at_event": after_sample,
                "centerline_side_relation_counts_full_lap": {
                    "opposite_centerline_sides": opposite,
                    "same_centerline_side": same_side,
                    "one_or_both_on_centerline": zero_side,
                },
                "lateral_separation_m_full_lap": _distribution(lateral_separations),
                "longitudinal_gap_m_full_lap": _distribution(longitudinal_gaps),
                "samples": samples,
                "pass_confirmed": False,
            })

    status_counts: dict[str, int] = {}
    all_opposite = all_same = all_zero = 0
    centered_counts = {
        "opposite_centerline_sides": 0,
        "same_centerline_side": 0,
        "one_or_both_on_centerline": 0,
    }
    for row in event_rows:
        status = str(row["status"])
        status_counts[status] = status_counts.get(status, 0) + 1
        counts = row.get("centerline_side_relation_counts_full_lap", {})
        all_opposite += int(counts.get("opposite_centerline_sides", 0))
        all_same += int(counts.get("same_centerline_side", 0))
        all_zero += int(counts.get("one_or_both_on_centerline", 0))
        centered = row.get("event_centered_sample")
        if centered:
            relation = centered["centerline_side_relation"]
            key = {
                "OPPOSITE_CENTERLINE_SIDES": "opposite_centerline_sides",
                "SAME_CENTERLINE_SIDE": "same_centerline_side",
                "ONE_OR_BOTH_ON_CENTERLINE": "one_or_both_on_centerline",
            }[relation]
            centered_counts[key] += 1
    return {
        "schema": "V201_SIGNED_LATERAL_GPS_DIAGNOSTIC_V1",
        "source_schema": v192.get("schema"),
        "geometry_source": geometry.get("source"),
        "geometry_source_commit": geometry.get("source_commit"),
        "method": {
            "gps_pairing": "exact common timestamps only",
            "alignment": "existing V194 rigid ICP alignment, independently per driver",
            "lateral_offset": "signed perpendicular distance to nearest candidate centerline segment; positive left of travel direction",
            "side_relation": "sign comparison only; no track-width or car-width assumption",
            "gps_interpolation": False,
            "thresholds": None,
            "promotion_policy": "DIAGNOSTIC_ONLY; pass_confirmed is always false",
        },
        "summary": {
            "candidate_events": len(event_rows),
            "status_counts": status_counts,
            "events_with_common_exact_gps": sum(
                row.get("status") == "SIGNED_LATERAL_OFFSETS_COMPUTED" for row in event_rows
            ),
            "exact_common_gps_samples": sum(
                int(row.get("common_exact_gps_timestamp_count", 0)) for row in event_rows
            ),
            "event_centered_side_relation_counts": centered_counts,
            "full_lap_side_relation_counts": {
                "opposite_centerline_sides": all_opposite,
                "same_centerline_side": all_same,
                "one_or_both_on_centerline": all_zero,
            },
            "confirmed_passes": 0,
        },
        "circuits": circuit_rows,
        "events": event_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v192", type=Path, required=True)
    parser.add_argument("--geometry", type=Path, default=Path("V141/tumftm_track_centerlines_v141.json"))
    parser.add_argument("--output", type=Path, default=Path("V201/gps_lateral_offsets_v201.json"))
    args = parser.parse_args()
    source = json.loads(args.v192.read_text(encoding="utf-8"))
    geometry = json.loads(args.geometry.read_text(encoding="utf-8"))
    result = audit_lateral_offsets(source, geometry)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
