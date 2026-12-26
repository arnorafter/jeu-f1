from __future__ import annotations

"""V197: cross-check exact event-time position snapshots against V195 GPS diagnostics.

Position snapshots are treated as recorded rank data, not proof of an on-track
pass. No interpolation, time window, or decision threshold is introduced.
"""

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


def parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"Timestamp without timezone: {value}")
    return parsed


def rank_order(attacker_position: int, defender_position: int) -> str:
    if attacker_position < defender_position:
        return "ATTACKER_AHEAD"
    if attacker_position > defender_position:
        return "DEFENDER_AHEAD"
    return "SAME_POSITION"


def _snapshot(
    stamp: datetime,
    attacker_map: dict[datetime, int],
    defender_map: dict[datetime, int],
    event_time: datetime,
) -> dict[str, Any]:
    attacker_position = int(attacker_map[stamp])
    defender_position = int(defender_map[stamp])
    return {
        "timestamp": stamp.isoformat(),
        "seconds_from_candidate_event": round((stamp - event_time).total_seconds(), 6),
        "attacker_position": attacker_position,
        "defender_position": defender_position,
        "attacker_minus_defender_rank": attacker_position - defender_position,
        "order": rank_order(attacker_position, defender_position),
    }


def compare_position_samples(
    event: dict[str, Any], v195_row: dict[str, Any] | None = None
) -> dict[str, Any]:
    candidate = event["candidate"]
    event_time = parse_time(str(candidate["date"]))
    attacker = int(candidate["overtaking_driver_number"])
    defender = int(candidate["overtaken_driver_number"])
    positions = event.get("position_samples_by_driver", {})
    attacker_rows = positions.get(str(attacker), [])
    defender_rows = positions.get(str(defender), [])

    attacker_map = {
        parse_time(str(row["date"])): int(row["position"])
        for row in attacker_rows
    }
    defender_map = {
        parse_time(str(row["date"])): int(row["position"])
        for row in defender_rows
    }
    common = sorted(set(attacker_map) & set(defender_map))
    if event_time not in attacker_map or event_time not in defender_map:
        return {
            "status": "NO_EXACT_EVENT_TIME_PAIR_SNAPSHOT",
            "common_timestamp_count": len(common),
            "event_time_snapshot": None,
            "previous_common_snapshot": None,
            "first_following_common_snapshot": None,
            "position_order_transition": None,
            "v195_gps_transition": v195_row.get("transition") if v195_row else None,
            "cross_source_check": "NOT_COMPARABLE",
            "pass_confirmed": False,
        }

    previous = [stamp for stamp in common if stamp < event_time]
    following = [stamp for stamp in common if stamp > event_time]
    at_event = _snapshot(event_time, attacker_map, defender_map, event_time)
    before = _snapshot(previous[-1], attacker_map, defender_map, event_time) if previous else None
    after = _snapshot(following[0], attacker_map, defender_map, event_time) if following else None

    transition = None
    cross_source = "NOT_COMPARABLE"
    if after is not None:
        transition = f"{at_event['order']}_TO_{after['order']}"
        gps_transition = v195_row.get("transition") if v195_row else None
        if at_event["order"] == "ATTACKER_AHEAD" and after["order"] == "DEFENDER_AHEAD":
            if gps_transition == "POSITIVE_TO_NEGATIVE":
                cross_source = "POSITION_AND_GPS_TRANSITION_AGREE"
            elif gps_transition == "NO_SIGN_CHANGE":
                cross_source = "POSITION_REVERSAL_BUT_GPS_NO_SIGN_CHANGE"
            else:
                cross_source = "POSITION_REVERSAL_GPS_NOT_COMPARABLE"
        elif gps_transition == "POSITIVE_TO_NEGATIVE":
            cross_source = "GPS_TRANSITION_WITHOUT_MATCHING_POSITION_REVERSAL"
        else:
            cross_source = "NO_POSITION_REVERSAL_OBSERVED"

    return {
        "status": "EVENT_TIME_PAIR_SNAPSHOT_WITH_FOLLOWING_SAMPLE" if after else "EVENT_TIME_PAIR_SNAPSHOT_ONLY",
        "common_timestamp_count": len(common),
        "event_time_snapshot": at_event,
        "previous_common_snapshot": before,
        "first_following_common_snapshot": after,
        "position_order_transition": transition,
        "v195_gps_transition": v195_row.get("transition") if v195_row else None,
        "cross_source_check": cross_source,
        "pass_confirmed": False,
    }


def audit_position_feed(v190: dict[str, Any], v195: dict[str, Any]) -> dict[str, Any]:
    gps_rows = {}
    for row in v195.get("events", []):
        key = (
            int(row["session_key"]),
            str(row["event_date"]),
            int(row["attacker_driver_number"]),
            int(row["defender_driver_number"]),
        )
        gps_rows[key] = row

    circuit_rows = []
    event_rows = []
    for circuit in v190.get("circuits", []):
        target = str(circuit.get("target"))
        candidates = circuit.get("sampled_events", [])
        circuit_rows.append({
            "circuit": target,
            "source_status": circuit.get("status"),
            "candidate_event_count": len(candidates),
        })
        for event in candidates:
            candidate = event["candidate"]
            key = (
                int(candidate["session_key"]),
                str(candidate["date"]),
                int(candidate["overtaking_driver_number"]),
                int(candidate["overtaken_driver_number"]),
            )
            gps_row = gps_rows.get(key)
            comparison = compare_position_samples(event, gps_row)
            event_rows.append({
                "circuit": target,
                "session_key": int(candidate["session_key"]),
                "event_date": str(candidate["date"]),
                "attacker_driver_number": int(candidate["overtaking_driver_number"]),
                "defender_driver_number": int(candidate["overtaken_driver_number"]),
                "source_position_after": candidate.get("position"),
                "capture_window": event.get("capture_window_utc"),
                "attacker_position_samples": event.get("position_samples_by_driver", {}).get(
                    str(candidate["overtaking_driver_number"]), []
                ),
                "defender_position_samples": event.get("position_samples_by_driver", {}).get(
                    str(candidate["overtaken_driver_number"]), []
                ),
                **comparison,
            })

    status_counts: dict[str, int] = {}
    transition_counts: dict[str, int] = {}
    cross_source_counts: dict[str, int] = {}
    for row in event_rows:
        status_counts[row["status"]] = status_counts.get(row["status"], 0) + 1
        transition = row.get("position_order_transition")
        if transition:
            transition_counts[transition] = transition_counts.get(transition, 0) + 1
        cross = row["cross_source_check"]
        cross_source_counts[cross] = cross_source_counts.get(cross, 0) + 1

    return {
        "schema": "V197_POSITION_FEED_CROSSCHECK_V1",
        "sources": {
            "v190_workflow_run_id": 51921943826,
            "v190_artifact_id": 17902446818,
            "v195_workflow_run_id": 51932125806,
            "v195_artifact_id": 17905412907,
        },
        "method": {
            "event_time_pairing": "exact timestamp equality for both drivers at candidate event time",
            "following_snapshot": "first exact common position timestamp strictly after the candidate event",
            "previous_snapshot": "last exact common position timestamp strictly before the candidate event",
            "interpolation": False,
            "time_thresholds": None,
            "promotion_policy": "POSITION_FEED_DIAGNOSTIC_ONLY; pass_confirmed is always false",
        },
        "summary": {
            "circuits": len(circuit_rows),
            "candidate_events": len(event_rows),
            "status_counts": status_counts,
            "position_order_transition_counts": transition_counts,
            "cross_source_check_counts": cross_source_counts,
            "events_with_exact_event_time_pair_snapshot": sum(
                row["event_time_snapshot"] is not None for row in event_rows
            ),
            "events_with_following_common_position_snapshot": sum(
                row["first_following_common_snapshot"] is not None for row in event_rows
            ),
            "confirmed_passes": 0,
        },
        "circuits": circuit_rows,
        "events": event_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v190", type=Path, required=True)
    parser.add_argument("--v195", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("V197/position_feed_crosscheck_v197.json"))
    args = parser.parse_args()
    v190 = json.loads(args.v190.read_text(encoding="utf-8"))
    v195 = json.loads(args.v195.read_text(encoding="utf-8"))
    result = audit_position_feed(v190, v195)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
