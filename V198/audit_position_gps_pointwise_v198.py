from __future__ import annotations

"""V198: pointwise cross-check of recorded rank snapshots and projected GPS positions.

Every source position snapshot is compared with the nearest recorded GPS sample
for each driver. GPS samples are never interpolated and no pass is confirmed.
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


def gps_order(attacker_minus_defender_progress_m: float) -> str:
    if attacker_minus_defender_progress_m > 0:
        return "ATTACKER_AHEAD"
    if attacker_minus_defender_progress_m < 0:
        return "DEFENDER_AHEAD"
    return "SAME_POSITION"


def gps_pair_sample_offsets_s(attacker_gps: dict[str, Any], defender_gps: dict[str, Any]) -> tuple[float, float]:
    """Return signed and absolute time skew between the two selected GPS samples."""
    attacker_time = parse_time(str(attacker_gps["gps_sample_timestamp"]))
    defender_time = parse_time(str(defender_gps["gps_sample_timestamp"]))
    signed = (attacker_time - defender_time).total_seconds()
    return round(signed, 6), round(abs(signed), 6)


def nearest_recorded_sample(
    rows: list[dict[str, Any]], projection: dict[str, Any], target_time: datetime
) -> dict[str, Any]:
    timestamps = [parse_time(str(row["date"])) for row in rows]
    index = min(range(len(timestamps)), key=lambda i: abs((timestamps[i] - target_time).total_seconds()))
    return {
        "gps_sample_timestamp": timestamps[index].isoformat(),
        "gps_sample_offset_from_position_snapshot_s": round(
            (timestamps[index] - target_time).total_seconds(), 6
        ),
        "track_progress_m": round(float(projection["progress_m"][index]), 3),
        "distance_to_centerline_m": round(
            float(projection["distance_to_centerline_m"][index]), 3
        ),
        "alignment_rmse_m": round(float(projection["alignment_rmse_m"]), 3),
        "direction": projection["direction"],
    }


def _index_v192(v192: dict[str, Any]) -> dict[tuple[int, str, int, int], dict[str, Any]]:
    result = {}
    for circuit in v192.get("circuits", []):
        for event in circuit.get("events", []):
            candidate = event["candidate"]
            key = (
                int(candidate["session_key"]),
                str(candidate["date"]),
                int(candidate["overtaking_driver_number"]),
                int(candidate["overtaken_driver_number"]),
            )
            result[key] = event
    return result


def audit_position_gps(v190: dict[str, Any], v192: dict[str, Any], geometry: dict[str, Any]) -> dict[str, Any]:
    v192_events = _index_v192(v192)
    tracks = {
        track["circuit"]: np.asarray(track["points"], dtype=float)
        for track in geometry.get("tracks", [])
    }
    projection_cache: dict[tuple[int, int, int], dict[str, Any]] = {}
    gps_rows_cache: dict[tuple[int, int, int], list[dict[str, Any]]] = {}
    circuit_rows = []
    event_rows = []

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
            candidate = event["candidate"]
            session = int(candidate["session_key"])
            event_date = str(candidate["date"])
            attacker = int(candidate["overtaking_driver_number"])
            defender = int(candidate["overtaken_driver_number"])
            key = (session, event_date, attacker, defender)
            full_event = v192_events.get(key)
            event_time = parse_time(event_date)
            position_rows = event.get("position_samples_by_driver", {})
            attacker_positions = position_rows.get(str(attacker), [])
            defender_positions = position_rows.get(str(defender), [])
            attacker_pos_map = {
                parse_time(str(row["date"])): int(row["position"])
                for row in attacker_positions
            }
            defender_pos_map = {
                parse_time(str(row["date"])): int(row["position"])
                for row in defender_positions
            }
            common_position_times = sorted(
                set(attacker_pos_map) & set(defender_pos_map)
            )
            event_time_position_snapshot = None
            if event_time in attacker_pos_map and event_time in defender_pos_map:
                event_time_position_snapshot = {
                    "timestamp": event_time.isoformat(),
                    "attacker_position": attacker_pos_map[event_time],
                    "defender_position": defender_pos_map[event_time],
                    "position_order": position_order(
                        attacker_pos_map[event_time], defender_pos_map[event_time]
                    ),
                }
            snapshot_rows = []

            if full_event is not None and full_event.get("status") == "FULL_LAP_SAMPLES_COLLECTED" and centerline is not None:
                for driver in (attacker, defender):
                    driver_key = str(driver)
                    lap = full_event.get("driver_laps", {}).get(driver_key)
                    rows = full_event.get("location_samples_by_driver", {}).get(driver_key, [])
                    if not lap or not rows:
                        continue
                    cache_key = (session, driver, int(lap["lap_number"]))
                    if cache_key not in projection_cache:
                        stamps = [parse_time(str(row["date"])) for row in rows]
                        if stamps != sorted(stamps):
                            raise ValueError(f"Unordered GPS samples for {target}, driver {driver}")
                        gps_raw = np.asarray([[float(row["x"]), float(row["y"])] for row in rows])
                        projection_cache[cache_key] = align_and_project(gps_raw, centerline)
                        gps_rows_cache[cache_key] = rows

                attacker_lap = full_event.get("driver_laps", {}).get(str(attacker))
                defender_lap = full_event.get("driver_laps", {}).get(str(defender))
                attacker_key = (
                    session, attacker, int(attacker_lap["lap_number"])
                ) if attacker_lap else None
                defender_key = (
                    session, defender, int(defender_lap["lap_number"])
                ) if defender_lap else None

                if attacker_key in projection_cache and defender_key in projection_cache:
                    track_length = float(projection_cache[attacker_key]["track_length_m"])
                    for stamp in common_position_times:
                        a = nearest_recorded_sample(
                            gps_rows_cache[attacker_key], projection_cache[attacker_key], stamp
                        )
                        d = nearest_recorded_sample(
                            gps_rows_cache[defender_key], projection_cache[defender_key], stamp
                        )
                        raw_gap = a["track_progress_m"] - d["track_progress_m"]
                        gps_gap = (raw_gap + track_length / 2.0) % track_length - track_length / 2.0
                        rank_a = attacker_pos_map[stamp]
                        rank_d = defender_pos_map[stamp]
                        p_order = position_order(rank_a, rank_d)
                        g_order = gps_order(gps_gap)
                        gps_pair_signed_skew_s, gps_pair_skew_s = gps_pair_sample_offsets_s(a, d)
                        snapshot_rows.append({
                            "position_timestamp": stamp.isoformat(),
                            "seconds_from_candidate_event": round(
                                (stamp - event_time).total_seconds(), 6
                            ),
                            "attacker_position": rank_a,
                            "defender_position": rank_d,
                            "position_order": p_order,
                            "attacker_gps": a,
                            "defender_gps": d,
                            "attacker_minus_defender_gps_progress_m": round(gps_gap, 3),
                            "gps_order": g_order,
                            "gps_attacker_minus_defender_sample_time_s": gps_pair_signed_skew_s,
                            "gps_pair_sample_skew_s": gps_pair_skew_s,
                            "cross_source_agreement": p_order == g_order,
                        })

            if centerline is None:
                status = "NO_CENTERLINE_IN_V141"
            elif full_event is None:
                status = "NO_V192_EVENT_MATCH"
            elif full_event.get("status") != "FULL_LAP_SAMPLES_COLLECTED":
                status = full_event.get("status", "NO_FULL_LAP_EVIDENCE")
            elif not snapshot_rows:
                status = "NO_COMMON_POSITION_SNAPSHOTS"
            else:
                status = "POINTWISE_POSITION_GPS_COMPARISON"

            event_rows.append({
                "circuit": target,
                "session_key": session,
                "event_date": event_date,
                "attacker_driver_number": attacker,
                "defender_driver_number": defender,
                "status": status,
                "position_snapshot_count": len(common_position_times),
                "event_time_position_snapshot": event_time_position_snapshot,
                "pointwise_comparison_count": len(snapshot_rows),
                "snapshots": snapshot_rows,
                "pass_confirmed": False,
            })

    agreement_counts: dict[str, int] = {}
    for event in event_rows:
        for snapshot in event["snapshots"]:
            result = "AGREE" if snapshot["cross_source_agreement"] else "DISAGREE"
            agreement_counts[result] = agreement_counts.get(result, 0) + 1
    status_counts: dict[str, int] = {}
    for event in event_rows:
        status_counts[event["status"]] = status_counts.get(event["status"], 0) + 1

    return {
        "schema": "V198_POSITION_GPS_POINTWISE_AUDIT_V1",
        "sources": {
            "v190_workflow_run_id": 51921943826,
            "v190_artifact_id": 17902446818,
            "v192_workflow_run_id": 51929022085,
            "v192_artifact_id": 17905391329,
            "geometry_source": geometry.get("source"),
            "geometry_source_commit": geometry.get("source_commit"),
            "geometry_license": geometry.get("license"),
            "geometry_attribution": geometry.get("attribution"),
        },
        "method": {
            "position_snapshots": "exact common recorded timestamps from V190",
            "gps_match": "nearest recorded GPS sample per driver to each position snapshot",
            "gps_interpolation": False,
            "position_interpolation": False,
            "time_thresholds": None,
            "promotion_policy": "POINTWISE_DIAGNOSTIC_ONLY; pass_confirmed is always false",
        },
        "summary": {
            "circuits": len(circuit_rows),
            "candidate_events": len(event_rows),
            "status_counts": status_counts,
            "pointwise_position_gps_comparisons": sum(len(row["snapshots"]) for row in event_rows),
            "cross_source_agreement_counts": agreement_counts,
            "events_with_exact_event_time_position_snapshot": sum(
                row["event_time_position_snapshot"] is not None for row in event_rows
            ),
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
    parser.add_argument("--output", type=Path, default=Path("V198/position_gps_pointwise_audit_v198.json"))
    args = parser.parse_args()
    v190 = json.loads(args.v190.read_text(encoding="utf-8"))
    v192 = json.loads(args.v192.read_text(encoding="utf-8"))
    geometry = json.loads(args.geometry.read_text(encoding="utf-8"))
    result = audit_position_gps(v190, v192, geometry)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
