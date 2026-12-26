from __future__ import annotations

"""V195: compare the immediately preceding and following synchronized GPS samples.

No time window or threshold is introduced: the audit uses the closest common
recorded timestamp strictly before and strictly after each V192 event.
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


def signed_circular_gap(attacker_progress_m: float, defender_progress_m: float, track_length_m: float) -> float:
    raw = attacker_progress_m - defender_progress_m
    return (raw + track_length_m / 2.0) % track_length_m - track_length_m / 2.0


def gap_transition(before_gap: float, after_gap: float) -> str:
    before_sign = 1 if before_gap > 0 else -1 if before_gap < 0 else 0
    after_sign = 1 if after_gap > 0 else -1 if after_gap < 0 else 0
    if before_sign < 0 and after_sign > 0:
        return "NEGATIVE_TO_POSITIVE"
    if before_sign > 0 and after_sign < 0:
        return "POSITIVE_TO_NEGATIVE"
    if before_sign == after_sign:
        return "NO_SIGN_CHANGE"
    return "TO_OR_FROM_ZERO"


def bracket_common_samples(
    attacker_rows: list[dict[str, Any]],
    defender_rows: list[dict[str, Any]],
    attacker_progress: np.ndarray,
    defender_progress: np.ndarray,
    event_time: datetime,
    track_length_m: float,
) -> dict[str, Any]:
    attacker_by_time = {
        parse_time(str(row["date"])): float(attacker_progress[i])
        for i, row in enumerate(attacker_rows)
    }
    defender_by_time = {
        parse_time(str(row["date"])): float(defender_progress[i])
        for i, row in enumerate(defender_rows)
    }
    common_times = sorted(set(attacker_by_time) & set(defender_by_time))
    before_times = [stamp for stamp in common_times if stamp < event_time]
    after_times = [stamp for stamp in common_times if stamp > event_time]
    if not before_times or not after_times:
        return {
            "common_timestamp_count": len(common_times),
            "status": "NO_PRE_AND_POST_COMMON_SAMPLE",
            "immediately_before": None,
            "immediately_after": None,
            "transition": None,
        }

    def sample(stamp: datetime) -> dict[str, Any]:
        gap = signed_circular_gap(attacker_by_time[stamp], defender_by_time[stamp], track_length_m)
        return {
            "timestamp": stamp.isoformat(),
            "offset_from_event_s": round((stamp - event_time).total_seconds(), 6),
            "attacker_progress_m": round(attacker_by_time[stamp], 3),
            "defender_progress_m": round(defender_by_time[stamp], 3),
            "attacker_minus_defender_gap_m": round(gap, 3),
        }

    before = sample(before_times[-1])
    after = sample(after_times[0])
    nearest_time = min(common_times, key=lambda stamp: abs((stamp - event_time).total_seconds()))
    at_event = sample(nearest_time)
    return {
        "common_timestamp_count": len(common_times),
        "status": "BRACKETED_BY_RECORDED_COMMON_SAMPLES",
        "nearest_common_sample_to_event": at_event,
        "immediately_before": before,
        "immediately_after": after,
        "transition": gap_transition(
            before["attacker_minus_defender_gap_m"],
            after["attacker_minus_defender_gap_m"],
        ),
    }


def audit_bracketed_transitions(v192: dict[str, Any], geometry: dict[str, Any]) -> dict[str, Any]:
    tracks = {
        track["circuit"]: np.asarray(track["points"], dtype=float)
        for track in geometry.get("tracks", [])
    }
    projection_cache: dict[tuple[int, int, int], dict[str, Any]] = {}
    row_cache: dict[tuple[int, int, int], list[dict[str, Any]]] = {}
    event_rows = []
    circuit_rows = []

    for circuit in v192.get("circuits", []):
        target = str(circuit.get("target"))
        geometry_name = CENTERLINE_MAP.get(target)
        centerline = tracks.get(geometry_name) if geometry_name else None
        events = circuit.get("events", [])
        circuit_rows.append({
            "circuit": target,
            "geometry_name": geometry_name,
            "source_status": circuit.get("status"),
            "event_count": len(events),
            "status": (
                "NO_CENTERLINE_IN_V141" if centerline is None
                else "NO_EVENTS_OR_NO_SOURCE_SESSION" if not events
                else "EVENTS_RETAINED"
            ),
        })

        for event in events:
            candidate = event["candidate"]
            event_time = parse_time(str(candidate["date"]))
            attacker = int(candidate["overtaking_driver_number"])
            defender = int(candidate["overtaken_driver_number"])
            base = {
                "circuit": target,
                "event_date": str(candidate["date"]),
                "session_key": int(candidate["session_key"]),
                "attacker_driver_number": attacker,
                "defender_driver_number": defender,
                "source_position_after": candidate.get("position"),
                "pass_confirmed": False,
                "lateral_position_available": False,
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

            driver_payload = {}
            missing = []
            for driver in (attacker, defender):
                key = str(driver)
                lap = event.get("driver_laps", {}).get(key)
                rows = event.get("location_samples_by_driver", {}).get(key, [])
                if not lap or not rows:
                    missing.append(driver)
                    continue
                cache_key = (int(candidate["session_key"]), driver, int(lap["lap_number"]))
                if cache_key not in projection_cache:
                    stamps = [parse_time(str(row["date"])) for row in rows]
                    if stamps != sorted(stamps):
                        raise ValueError(f"Unordered GPS samples: {target}, driver {driver}")
                    gps_raw = np.asarray([[float(row["x"]), float(row["y"])] for row in rows], dtype=float)
                    projection_cache[cache_key] = align_and_project(gps_raw, centerline)
                    row_cache[cache_key] = rows
                driver_payload[key] = {
                    "lap_number": int(lap["lap_number"]),
                    "position_feed_sample_count": len(
                        event.get("position_samples_by_driver", {}).get(key, [])
                    ),
                    "projection": projection_cache[cache_key],
                    "rows": row_cache[cache_key],
                }
            if missing:
                event_rows.append({**base, "status": "INCOMPLETE_DRIVER_PROJECTION", "missing_driver_numbers": missing})
                continue

            a = driver_payload[str(attacker)]
            d = driver_payload[str(defender)]
            track_length = float(a["projection"]["track_length_m"])
            bracket = bracket_common_samples(
                a["rows"], d["rows"],
                a["projection"]["progress_m"], d["projection"]["progress_m"],
                event_time, track_length,
            )
            event_rows.append({
                **base,
                "status": bracket["status"],
                "track_length_m": round(track_length, 3),
                "lap_number_difference_attacker_minus_defender": (
                    a["lap_number"] - d["lap_number"]
                ),
                "attacker_position_feed_sample_count": a["position_feed_sample_count"],
                "defender_position_feed_sample_count": d["position_feed_sample_count"],
                "attacker_alignment_rmse_m": round(float(a["projection"]["alignment_rmse_m"]), 3),
                "defender_alignment_rmse_m": round(float(d["projection"]["alignment_rmse_m"]), 3),
                **bracket,
            })

    status_counts: dict[str, int] = {}
    transition_counts: dict[str, int] = {}
    for row in event_rows:
        status_counts[row["status"]] = status_counts.get(row["status"], 0) + 1
        if row.get("transition"):
            transition_counts[row["transition"]] = transition_counts.get(row["transition"], 0) + 1
    return {
        "schema": "V195_BRACKETED_LONGITUDINAL_TRANSITIONS_V1",
        "sources": {
            "v192_workflow_run_id": 51929022085,
            "v192_artifact_id": 17905391329,
            "geometry_source": geometry.get("source"),
            "geometry_source_commit": geometry.get("source_commit"),
            "geometry_license": geometry.get("license"),
            "geometry_attribution": geometry.get("attribution"),
        },
        "method": {
            "projection": "rigid 2D ICP followed by nearest-centerline-segment projection",
            "time_pairing": "exact intersection of recorded timestamps from both drivers",
            "bracketing": "immediately preceding and following common timestamps strictly around the event",
            "interpolation": False,
            "time_windows": None,
            "decision_thresholds": None,
            "promotion_policy": "DIAGNOSTIC_ONLY; pass_confirmed is always false",
        },
        "summary": {
            "circuits": len(circuit_rows),
            "candidate_events": len(event_rows),
            "unique_driver_lap_projections": len(projection_cache),
            "status_counts": status_counts,
            "longitudinal_transition_counts": transition_counts,
            "confirmed_passes": 0,
        },
        "circuits": circuit_rows,
        "events": event_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v192", type=Path, required=True)
    parser.add_argument("--geometry", type=Path, default=Path("V141/tumftm_track_centerlines_v141.json"))
    parser.add_argument("--output", type=Path, default=Path("V195/bracketed_order_transitions_v195.json"))
    args = parser.parse_args()
    v192 = json.loads(args.v192.read_text(encoding="utf-8"))
    geometry = json.loads(args.geometry.read_text(encoding="utf-8"))
    result = audit_bracketed_transitions(v192, geometry)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
