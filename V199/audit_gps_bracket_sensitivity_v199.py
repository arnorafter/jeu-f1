from __future__ import annotations

"""V199: bracket each position snapshot with exact common GPS timestamps.

The audit checks whether the nearest common GPS samples before/after a rank
snapshot support, contradict, or straddle the recorded rank order. No GPS
interpolation or timing threshold is used.
"""

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

from V194.compare_event_relative_progress_v194 import (
    CENTERLINE_MAP,
    align_and_project,
    parse_time,
)


def position_order(attacker_position: int, defender_position: int) -> str:
    if attacker_position < defender_position:
        return "ATTACKER_AHEAD"
    if attacker_position > defender_position:
        return "DEFENDER_AHEAD"
    return "SAME_POSITION"


def gps_order(gap_m: float) -> str:
    if gap_m > 0:
        return "ATTACKER_AHEAD"
    if gap_m < 0:
        return "DEFENDER_AHEAD"
    return "SAME_POSITION"


def classify_bracket(
    position: str,
    before: str | None,
    after: str | None,
    same_timestamp: bool,
) -> str:
    if before is None or after is None:
        return "NO_COMPLETE_GPS_BRACKET"
    if before != after:
        return "GPS_BRACKET_SPANS_ORDER_CHANGE"
    if before == position:
        return "GPS_BRACKET_SUPPORTS_POSITION"
    return "GPS_BRACKET_DISAGREES_WITH_POSITION"


def _gps_gap(
    stamp: datetime,
    attacker_progress: dict[datetime, float],
    defender_progress: dict[datetime, float],
    track_length: float,
) -> dict[str, Any]:
    raw = attacker_progress[stamp] - defender_progress[stamp]
    gap = (raw + track_length / 2.0) % track_length - track_length / 2.0
    return {
        "timestamp": stamp.isoformat(),
        "attacker_progress_m": round(attacker_progress[stamp], 3),
        "defender_progress_m": round(defender_progress[stamp], 3),
        "attacker_minus_defender_gap_m": round(gap, 3),
        "gps_order": gps_order(gap),
    }


def audit_gps_brackets(v190: dict[str, Any], v192: dict[str, Any], geometry: dict[str, Any]) -> dict[str, Any]:
    full_events = {}
    for circuit in v192.get("circuits", []):
        for event in circuit.get("events", []):
            c = event["candidate"]
            full_events[(
                int(c["session_key"]), str(c["date"]),
                int(c["overtaking_driver_number"]), int(c["overtaken_driver_number"]),
            )] = event

    tracks = {
        track["circuit"]: np.asarray(track["points"], dtype=float)
        for track in geometry.get("tracks", [])
    }
    cache: dict[tuple[int, int, int], dict[str, Any]] = {}
    row_cache: dict[tuple[int, int, int], list[dict[str, Any]]] = {}
    circuit_rows, event_rows = [], []

    for circuit in v190.get("circuits", []):
        target = str(circuit.get("target"))
        geometry_name = CENTERLINE_MAP.get(target)
        centerline = tracks.get(geometry_name) if geometry_name else None
        candidates = circuit.get("sampled_events", [])
        circuit_rows.append({
            "circuit": target,
            "source_status": circuit.get("status"),
            "candidate_event_count": len(candidates),
            "geometry_name": geometry_name,
            "geometry_available": centerline is not None,
        })

        for event in candidates:
            c = event["candidate"]
            session = int(c["session_key"])
            date = str(c["date"])
            attacker = int(c["overtaking_driver_number"])
            defender = int(c["overtaken_driver_number"])
            key = (session, date, attacker, defender)
            full = full_events.get(key)
            event_time = parse_time(date)
            pos_rows = event.get("position_samples_by_driver", {})
            a_pos_rows = pos_rows.get(str(attacker), [])
            d_pos_rows = pos_rows.get(str(defender), [])
            a_pos = {parse_time(str(x["date"])): int(x["position"]) for x in a_pos_rows}
            d_pos = {parse_time(str(x["date"])): int(x["position"]) for x in d_pos_rows}
            common_pos = sorted(set(a_pos) & set(d_pos))
            snapshot_rows = []

            if centerline is not None and full and full.get("status") == "FULL_LAP_SAMPLES_COLLECTED":
                driver_data = {}
                for driver in (attacker, defender):
                    driver_key = str(driver)
                    lap = full.get("driver_laps", {}).get(driver_key)
                    rows = full.get("location_samples_by_driver", {}).get(driver_key, [])
                    if not lap or not rows:
                        continue
                    cache_key = (session, driver, int(lap["lap_number"]))
                    if cache_key not in cache:
                        stamps = [parse_time(str(row["date"])) for row in rows]
                        if stamps != sorted(stamps):
                            raise ValueError(f"Unordered GPS samples: {target}, driver {driver}")
                        raw = np.asarray([[float(row["x"]), float(row["y"])] for row in rows])
                        cache[cache_key] = align_and_project(raw, centerline)
                        row_cache[cache_key] = rows
                    driver_data[driver_key] = cache_key

                if str(attacker) in driver_data and str(defender) in driver_data:
                    a_key, d_key = driver_data[str(attacker)], driver_data[str(defender)]
                    a_rows, d_rows = row_cache[a_key], row_cache[d_key]
                    a_times = [parse_time(str(row["date"])) for row in a_rows]
                    d_times = [parse_time(str(row["date"])) for row in d_rows]
                    a_progress = {
                        stamp: float(cache[a_key]["progress_m"][i])
                        for i, stamp in enumerate(a_times)
                    }
                    d_progress = {
                        stamp: float(cache[d_key]["progress_m"][i])
                        for i, stamp in enumerate(d_times)
                    }
                    common_gps = sorted(set(a_progress) & set(d_progress))
                    track_length = float(cache[a_key]["track_length_m"])
                    for stamp in common_pos:
                        before_times = [gps_time for gps_time in common_gps if gps_time <= stamp]
                        after_times = [gps_time for gps_time in common_gps if gps_time >= stamp]
                        before_time = before_times[-1] if before_times else None
                        after_time = after_times[0] if after_times else None
                        before = _gps_gap(before_time, a_progress, d_progress, track_length) if before_time else None
                        after = _gps_gap(after_time, a_progress, d_progress, track_length) if after_time else None
                        p_order = position_order(a_pos[stamp], d_pos[stamp])
                        same_time = before_time is not None and before_time == after_time
                        bracket_status = classify_bracket(
                            p_order,
                            before["gps_order"] if before else None,
                            after["gps_order"] if after else None,
                            same_time,
                        )
                        snapshot_rows.append({
                            "position_timestamp": stamp.isoformat(),
                            "seconds_from_candidate_event": round((stamp - event_time).total_seconds(), 6),
                            "attacker_position": a_pos[stamp],
                            "defender_position": d_pos[stamp],
                            "position_order": p_order,
                            "gps_sample_before_or_at": before,
                            "gps_sample_after_or_at": after,
                            "before_gps_offset_from_position_s": (
                                round((before_time - stamp).total_seconds(), 6) if before_time else None
                            ),
                            "after_gps_offset_from_position_s": (
                                round((after_time - stamp).total_seconds(), 6) if after_time else None
                            ),
                            "same_gps_timestamp_bracket": same_time,
                            "bracket_status": bracket_status,
                        })

            if centerline is None:
                status = "NO_CENTERLINE_IN_V141"
            elif full is None:
                status = "NO_V192_EVENT_MATCH"
            elif full.get("status") != "FULL_LAP_SAMPLES_COLLECTED":
                status = full.get("status", "NO_FULL_LAP_EVIDENCE")
            elif not snapshot_rows:
                status = "NO_COMMON_POSITION_GPS_BRACKET"
            else:
                status = "GPS_BRACKETS_AUDITED"

            event_rows.append({
                "circuit": target,
                "session_key": session,
                "event_date": date,
                "attacker_driver_number": attacker,
                "defender_driver_number": defender,
                "status": status,
                "position_snapshot_count": len(common_pos),
                "gps_bracket_count": len(snapshot_rows),
                "snapshots": snapshot_rows,
                "pass_confirmed": False,
            })

    status_counts: dict[str, int] = {}
    bracket_counts: dict[str, int] = {}
    for row in event_rows:
        status_counts[row["status"]] = status_counts.get(row["status"], 0) + 1
        for snapshot in row["snapshots"]:
            label = snapshot["bracket_status"]
            bracket_counts[label] = bracket_counts.get(label, 0) + 1
    return {
        "schema": "V199_GPS_BRACKET_SENSITIVITY_V1",
        "sources": {
            "v190_workflow_run_id": 51921943826,
            "v190_artifact_id": 17902446818,
            "v192_workflow_run_id": 51929022085,
            "v192_artifact_id": 17905391329,
            "geometry_source": geometry.get("source"),
            "geometry_source_commit": geometry.get("source_commit"),
        },
        "method": {
            "position_timestamps": "exact common V190 position timestamps",
            "gps_pairing": "exact common GPS timestamps from both drivers",
            "bracket": "last common GPS timestamp <= position timestamp and first >= position timestamp",
            "gps_interpolation": False,
            "time_thresholds": None,
            "promotion_policy": "DIAGNOSTIC_ONLY; pass_confirmed is always false",
        },
        "summary": {
            "circuits": len(circuit_rows),
            "candidate_events": len(event_rows),
            "status_counts": status_counts,
            "position_snapshots_bracketed": sum(len(row["snapshots"]) for row in event_rows),
            "gps_bracket_status_counts": bracket_counts,
            "confirmed_passes": 0,
        },
        "circuits": circuit_rows,
        "events": event_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v190", type=Path, required=True)
    parser.add_argument("--v192", type=Path, required=True)
    parser.add_argument("--geometry", type=Path, default=Path("V141/tumftm_track_centerlines_v141.json"))
    parser.add_argument("--output", type=Path, default=Path("V199/gps_bracket_sensitivity_v199.json"))
    args = parser.parse_args()
    v190 = json.loads(args.v190.read_text(encoding="utf-8"))
    v192 = json.loads(args.v192.read_text(encoding="utf-8"))
    geometry = json.loads(args.geometry.read_text(encoding="utf-8"))
    result = audit_gps_brackets(v190, v192, geometry)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
