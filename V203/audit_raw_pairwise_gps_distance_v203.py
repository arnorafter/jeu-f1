from __future__ import annotations

"""V203: direct pairwise GPS distance at exact common timestamps.

The distance is computed from the two raw OpenF1 XY samples in the same
session coordinate frame. No centerline alignment is required. This is a
2D point-to-point separation, not a car-body overlap or pass confirmation.
"""

import argparse
import json
import math
from datetime import datetime
from pathlib import Path
from statistics import median
from typing import Any

from V194.compare_event_relative_progress_v194 import (
    GPS_COORDINATE_SCALE_TO_METERS,
    parse_time,
)


def pairwise_distance_m(
    attacker_x: float,
    attacker_y: float,
    defender_x: float,
    defender_y: float,
) -> dict[str, float]:
    values = (attacker_x, attacker_y, defender_x, defender_y)
    if not all(math.isfinite(float(value)) for value in values):
        raise ValueError("GPS coordinates must be finite")
    dx_units = float(attacker_x) - float(defender_x)
    dy_units = float(attacker_y) - float(defender_y)
    return {
        "dx_raw_units": round(dx_units, 6),
        "dy_raw_units": round(dy_units, 6),
        "distance_m": math.hypot(dx_units, dy_units) * GPS_COORDINATE_SCALE_TO_METERS,
    }


def _distribution(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"count": 0, "min_m": None, "median_m": None, "max_m": None}
    return {
        "count": len(values),
        "min_m": round(min(values), 3),
        "median_m": round(float(median(values)), 3),
        "max_m": round(max(values), 3),
    }


def _timestamp_map(rows: list[dict[str, Any]], circuit: str, driver: int) -> dict[datetime, dict[str, Any]]:
    stamps = [parse_time(str(row["date"])) for row in rows]
    if stamps != sorted(stamps):
        raise ValueError(f"Unordered GPS samples: {circuit}, driver {driver}")
    if len(stamps) != len(set(stamps)):
        raise ValueError(f"Duplicate GPS timestamps: {circuit}, driver {driver}")
    return {stamp: row for stamp, row in zip(stamps, rows)}


def _sample(
    stamp: datetime,
    event_time: datetime,
    attacker_row: dict[str, Any],
    defender_row: dict[str, Any],
) -> dict[str, Any]:
    distance = pairwise_distance_m(
        float(attacker_row["x"]), float(attacker_row["y"]),
        float(defender_row["x"]), float(defender_row["y"]),
    )
    return {
        "timestamp": stamp.isoformat(),
        "seconds_from_candidate_event": round((stamp - event_time).total_seconds(), 6),
        **distance,
    }


def audit_raw_pairwise_distances(
    v192: dict[str, Any],
    v202: dict[str, Any],
) -> dict[str, Any]:
    v202_events = {}
    for row in v202.get("events", []):
        key = (
            int(row.get("session_key", -1)),
            str(row.get("event_date")),
            int(row.get("attacker_driver_number", -1)),
            int(row.get("defender_driver_number", -1)),
        )
        v202_events[key] = row

    event_rows: list[dict[str, Any]] = []
    for circuit in v192.get("circuits", []):
        target = str(circuit.get("target"))
        for event in circuit.get("events", []):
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
            if event.get("status") != "FULL_LAP_SAMPLES_COLLECTED":
                event_rows.append({**base, "status": event.get("status", "NO_FULL_LAP_EVIDENCE")})
                continue

            a_rows = event.get("location_samples_by_driver", {}).get(str(attacker), [])
            d_rows = event.get("location_samples_by_driver", {}).get(str(defender), [])
            if not a_rows or not d_rows:
                event_rows.append({**base, "status": "MISSING_DRIVER_GPS"})
                continue
            a_map = _timestamp_map(a_rows, target, attacker)
            d_map = _timestamp_map(d_rows, target, defender)
            common = sorted(set(a_map) & set(d_map))
            if not common:
                event_rows.append({**base, "status": "NO_EXACT_COMMON_GPS_TIMESTAMPS"})
                continue

            distances = []
            for stamp in common:
                distances.append(pairwise_distance_m(
                    float(a_map[stamp]["x"]), float(a_map[stamp]["y"]),
                    float(d_map[stamp]["x"]), float(d_map[stamp]["y"]),
                )["distance_m"])
            nearest = min(common, key=lambda stamp: abs((stamp - event_time).total_seconds()))
            before_times = [stamp for stamp in common if stamp <= event_time]
            after_times = [stamp for stamp in common if stamp >= event_time]
            nearest_sample = _sample(nearest, event_time, a_map[nearest], d_map[nearest])
            before_sample = (
                _sample(before_times[-1], event_time, a_map[before_times[-1]], d_map[before_times[-1]])
                if before_times else None
            )
            after_sample = (
                _sample(after_times[0], event_time, a_map[after_times[0]], d_map[after_times[0]])
                if after_times else None
            )

            prior = v202_events.get(key, {})
            prior_sample = prior.get("event_centered_sample")
            projected_distance = None
            projection_difference = None
            if prior_sample:
                projected_distance = math.hypot(
                    float(prior_sample["longitudinal_gap_m"]),
                    float(prior_sample["attacker_minus_defender_lateral_m"]),
                )
                projection_difference = abs(
                    float(nearest_sample["distance_m"]) - projected_distance
                )
            event_rows.append({
                **base,
                "status": "RAW_PAIRWISE_DISTANCE_COMPUTED",
                "common_exact_gps_timestamp_count": len(common),
                "event_centered_sample": nearest_sample,
                "gps_sample_before_or_at_event": before_sample,
                "gps_sample_after_or_at_event": after_sample,
                "full_lap_distance_m": _distribution(distances),
                "v202_projected_pair_distance_m": (
                    round(projected_distance, 3) if projected_distance is not None else None
                ),
                "absolute_difference_raw_vs_v202_m": (
                    round(projection_difference, 3) if projection_difference is not None else None
                ),
                "pass_confirmed": False,
            })

    status_counts: dict[str, int] = {}
    event_distances, nearest_offsets, projection_errors = [], [], []
    for row in event_rows:
        status = str(row["status"])
        status_counts[status] = status_counts.get(status, 0) + 1
        sample = row.get("event_centered_sample")
        if sample:
            event_distances.append(float(sample["distance_m"]))
            nearest_offsets.append(abs(float(sample["seconds_from_candidate_event"])))
        if row.get("absolute_difference_raw_vs_v202_m") is not None:
            projection_errors.append(float(row["absolute_difference_raw_vs_v202_m"]))

    return {
        "schema": "V203_RAW_PAIRWISE_GPS_DISTANCE_V1",
        "source_schema": v192.get("schema"),
        "comparison_schema": v202.get("schema"),
        "method": {
            "distance": "Euclidean distance between raw XY coordinates at exact common GPS timestamps",
            "coordinate_scale_to_meters": GPS_COORDINATE_SCALE_TO_METERS,
            "alignment": "none; both raw points are in the same OpenF1 session coordinate frame",
            "gps_interpolation": False,
            "track_geometry_required": False,
            "promotion_policy": "DIAGNOSTIC_ONLY; pass_confirmed is always false",
        },
        "summary": {
            "candidate_events": len(event_rows),
            "status_counts": status_counts,
            "event_centered_raw_pairwise_distance_m": _distribution(event_distances),
            "absolute_nearest_timestamp_offset_s": {
                "count": len(nearest_offsets),
                "median_s": round(float(median(nearest_offsets)), 6) if nearest_offsets else None,
                "max_s": round(max(nearest_offsets), 6) if nearest_offsets else None,
            },
            "raw_vs_v202_projected_distance_abs_difference_m": _distribution(projection_errors),
            "confirmed_passes": 0,
        },
        "events": event_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v192", type=Path, required=True)
    parser.add_argument("--v202", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("V203/raw_pairwise_gps_distance_v203.json"))
    args = parser.parse_args()
    v192 = json.loads(args.v192.read_text(encoding="utf-8"))
    v202 = json.loads(args.v202.read_text(encoding="utf-8"))
    result = audit_raw_pairwise_distances(v192, v202)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
