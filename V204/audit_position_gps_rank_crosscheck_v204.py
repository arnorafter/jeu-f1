from __future__ import annotations

"""V204: cross-check recorded rank snapshots with exact common GPS distance brackets.

No interpolation or threshold is used. Rank changes and point-to-point GPS
separation are reported as separate observations, never as pass confirmation.
"""

import argparse
import json
import math
from datetime import datetime
from pathlib import Path
from statistics import median
from typing import Any

from V194.compare_event_relative_progress_v194 import GPS_COORDINATE_SCALE_TO_METERS, parse_time


def position_order(attacker_position: int, defender_position: int) -> str:
    if attacker_position < defender_position:
        return "ATTACKER_AHEAD"
    if attacker_position > defender_position:
        return "DEFENDER_AHEAD"
    return "SAME_POSITION"


def first_following_timestamp(common_timestamps: list[datetime], event_time: datetime) -> datetime | None:
    return next((stamp for stamp in common_timestamps if stamp > event_time), None)


def gps_bracket_timestamps(common_gps_timestamps: list[datetime], target_time: datetime) -> tuple[datetime | None, datetime | None]:
    before = [stamp for stamp in common_gps_timestamps if stamp <= target_time]
    after = [stamp for stamp in common_gps_timestamps if stamp >= target_time]
    return (before[-1] if before else None, after[0] if after else None)


def _distance_sample(stamp: datetime, target_time: datetime, attacker_row: dict[str, Any], defender_row: dict[str, Any]) -> dict[str, Any]:
    dx = float(attacker_row["x"]) - float(defender_row["x"])
    dy = float(attacker_row["y"]) - float(defender_row["y"])
    distance = math.hypot(dx, dy) * GPS_COORDINATE_SCALE_TO_METERS
    return {
        "gps_timestamp": stamp.isoformat(),
        "seconds_from_target_snapshot": round((stamp - target_time).total_seconds(), 6),
        "dx_raw_units": round(dx, 6),
        "dy_raw_units": round(dy, 6),
        "pairwise_distance_m": round(distance, 3),
    }


def _position_map(rows: list[dict[str, Any]], circuit: str, driver: int) -> dict[datetime, int]:
    stamps = [parse_time(str(row["date"])) for row in rows]
    if stamps != sorted(stamps):
        raise ValueError(f"Unordered position snapshots: {circuit}, driver {driver}")
    if len(stamps) != len(set(stamps)):
        raise ValueError(f"Duplicate position timestamps: {circuit}, driver {driver}")
    return {stamp: int(row["position"]) for stamp, row in zip(stamps, rows)}


def _gps_maps(event: dict[str, Any], circuit: str, attacker: int, defender: int):
    rows_a = event.get("location_samples_by_driver", {}).get(str(attacker), [])
    rows_d = event.get("location_samples_by_driver", {}).get(str(defender), [])
    if not rows_a or not rows_d:
        return None
    stamps_a = [parse_time(str(row["date"])) for row in rows_a]
    stamps_d = [parse_time(str(row["date"])) for row in rows_d]
    for stamps, driver in ((stamps_a, attacker), (stamps_d, defender)):
        if stamps != sorted(stamps) or len(stamps) != len(set(stamps)):
            raise ValueError(f"GPS timestamps unordered or duplicated: {circuit}, driver {driver}")
    map_a = {stamp: row for stamp, row in zip(stamps_a, rows_a)}
    map_d = {stamp: row for stamp, row in zip(stamps_d, rows_d)}
    return map_a, map_d, sorted(set(map_a) & set(map_d))


def _bracket_for_target(target_time: datetime, gps_data):
    if gps_data is None:
        return None
    map_a, map_d, common = gps_data
    before, after = gps_bracket_timestamps(common, target_time)
    return {
        "before_or_at": _distance_sample(before, target_time, map_a[before], map_d[before]) if before else None,
        "after_or_at": _distance_sample(after, target_time, map_a[after], map_d[after]) if after else None,
        "same_gps_timestamp": before is not None and before == after,
    }


def audit_rank_gps_crosscheck(v190: dict[str, Any], v192: dict[str, Any]) -> dict[str, Any]:
    full_events = {}
    for circuit in v192.get("circuits", []):
        for event in circuit.get("events", []):
            c = event["candidate"]
            key = (int(c["session_key"]), str(c["date"]), int(c["overtaking_driver_number"]), int(c["overtaken_driver_number"]))
            full_events[key] = event

    circuit_rows, event_rows = [], []
    for circuit in v190.get("circuits", []):
        target = str(circuit.get("target"))
        source_events = circuit.get("sampled_events", [])
        circuit_rows.append({"circuit": target, "candidate_event_count": len(source_events)})
        for event in source_events:
            c = event["candidate"]
            session = int(c["session_key"])
            event_time = parse_time(str(c["date"]))
            attacker = int(c["overtaking_driver_number"])
            defender = int(c["overtaken_driver_number"])
            key = (session, str(c["date"]), attacker, defender)
            base = {
                "circuit": target,
                "session_key": session,
                "event_date": str(c["date"]),
                "attacker_driver_number": attacker,
                "defender_driver_number": defender,
                "pass_confirmed": False,
            }

            positions = event.get("position_samples_by_driver", {})
            rows_a = positions.get(str(attacker), [])
            rows_d = positions.get(str(defender), [])
            if not rows_a or not rows_d:
                event_rows.append({**base, "status": "MISSING_POSITION_FEED"})
                continue
            pos_a = _position_map(rows_a, target, attacker)
            pos_d = _position_map(rows_d, target, defender)
            common_positions = sorted(set(pos_a) & set(pos_d))
            if event_time not in set(common_positions):
                event_rows.append({**base, "status": "NO_EXACT_COMMON_POSITION_SNAPSHOT_AT_EVENT", "common_position_snapshot_count": len(common_positions)})
                continue

            event_order = position_order(pos_a[event_time], pos_d[event_time])
            next_time = first_following_timestamp(common_positions, event_time)
            next_snapshot = None
            if next_time is not None:
                next_snapshot = {
                    "timestamp": next_time.isoformat(),
                    "seconds_after_event": round((next_time - event_time).total_seconds(), 6),
                    "attacker_position": pos_a[next_time],
                    "defender_position": pos_d[next_time],
                    "position_order": position_order(pos_a[next_time], pos_d[next_time]),
                }
            event_snapshot = {
                "timestamp": event_time.isoformat(),
                "attacker_position": pos_a[event_time],
                "defender_position": pos_d[event_time],
                "position_order": event_order,
            }

            full = full_events.get(key)
            gps_data = None
            gps_status = "NO_V192_EVENT_MATCH" if full is None else full.get("status", "UNKNOWN")
            if full and full.get("status") == "FULL_LAP_SAMPLES_COLLECTED":
                gps_data = _gps_maps(full, target, attacker, defender)
                if gps_data is not None:
                    gps_status = "COMMON_GPS_AVAILABLE"
            event_gps_bracket = _bracket_for_target(event_time, gps_data)
            next_gps_bracket = _bracket_for_target(next_time, gps_data) if next_time is not None else None

            event_rows.append({
                **base,
                "status": "RANK_SNAPSHOTS_CROSSCHECKED",
                "common_position_snapshot_count": len(common_positions),
                "event_position_snapshot": event_snapshot,
                "first_following_position_snapshot": next_snapshot,
                "position_order_changed_at_next_snapshot": next_snapshot["position_order"] != event_order if next_snapshot else None,
                "gps_status": gps_status,
                "event_gps_bracket": event_gps_bracket,
                "next_position_gps_bracket": next_gps_bracket,
                "pass_confirmed": False,
            })

    status_counts: dict[str, int] = {}
    next_snapshot_rows = []
    event_distance_rows, next_distance_rows = [], []
    changed = unchanged = 0
    for row in event_rows:
        status = str(row["status"])
        status_counts[status] = status_counts.get(status, 0) + 1
        next_snapshot = row.get("first_following_position_snapshot")
        if next_snapshot:
            next_snapshot_rows.append(next_snapshot)
            if row["position_order_changed_at_next_snapshot"]:
                changed += 1
            else:
                unchanged += 1
        for key, target in (("event_gps_bracket", event_distance_rows), ("next_position_gps_bracket", next_distance_rows)):
            bracket = row.get(key)
            if bracket:
                for side in ("before_or_at", "after_or_at"):
                    sample = bracket.get(side)
                    if sample:
                        target.append(float(sample["pairwise_distance_m"]))

    def dist(values: list[float]) -> dict[str, Any]:
        if not values:
            return {"count": 0, "min_m": None, "median_m": None, "max_m": None}
        return {"count": len(values), "min_m": round(min(values), 3), "median_m": round(float(median(values)), 3), "max_m": round(max(values), 3)}

    return {
        "schema": "V204_POSITION_GPS_RANK_CROSSCHECK_V1",
        "position_source_schema": v190.get("schema"),
        "gps_source_schema": v192.get("schema"),
        "method": {
            "rank_pairing": "exact common position timestamps for both drivers",
            "next_snapshot": "first common position timestamp strictly after candidate event",
            "gps_pairing": "last and first exact common GPS timestamps around each position snapshot",
            "gps_distance": "raw XY Euclidean distance using V194 scale 0.1 m per unit",
            "gps_interpolation": False,
            "thresholds": None,
            "promotion_policy": "DIAGNOSTIC_ONLY; pass_confirmed is always false",
        },
        "summary": {
            "candidate_events": len(event_rows),
            "status_counts": status_counts,
            "events_with_following_position_snapshot": len(next_snapshot_rows),
            "next_position_order_changes": changed,
            "next_position_order_unchanged": unchanged,
            "event_gps_bracket_distances_m": dist(event_distance_rows),
            "next_snapshot_gps_bracket_distances_m": dist(next_distance_rows),
            "confirmed_passes": 0,
        },
        "circuits": circuit_rows,
        "events": event_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v190", type=Path, required=True)
    parser.add_argument("--v192", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("V204/position_gps_rank_crosscheck_v204.json"))
    args = parser.parse_args()
    v190 = json.loads(args.v190.read_text(encoding="utf-8"))
    v192 = json.loads(args.v192.read_text(encoding="utf-8"))
    result = audit_rank_gps_crosscheck(v190, v192)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
