from __future__ import annotations

"""V196: join longitudinal event diagnostics with pit and race-control context.

Context is reported with signed time offsets. No proximity threshold or
automatic event classification is introduced.
"""

import argparse
import json
import re
import statistics
from datetime import datetime
from pathlib import Path
from typing import Any


def parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"Timestamp without timezone: {value}")
    return parsed


def _record_time(record: dict[str, Any]) -> datetime:
    return parse_time(str(record["date"]))


def _with_offset(record: dict[str, Any], event_time: datetime) -> dict[str, Any]:
    return {
        **record,
        "seconds_from_candidate_event": round((_record_time(record) - event_time).total_seconds(), 3),
    }


def _nearest_before_after(
    records: list[dict[str, Any]], event_time: datetime
) -> dict[str, Any]:
    ordered = sorted(records, key=_record_time)
    before = [row for row in ordered if _record_time(row) <= event_time]
    after = [row for row in ordered if _record_time(row) >= event_time]
    return {
        "nearest_before_or_at": _with_offset(before[-1], event_time) if before else None,
        "nearest_after_or_at": _with_offset(after[0], event_time) if after else None,
    }


def _mentions_driver(message: str, driver: int) -> bool:
    escaped = re.escape(str(driver))
    patterns = (
        rf"\bCAR\s+{escaped}\b",
        rf"\bCARS\s+{escaped}\b",
        rf"\bAND\s+{escaped}\s*\(",
    )
    return any(re.search(pattern, message, flags=re.IGNORECASE) for pattern in patterns)


def _pair_mentions(records: list[dict[str, Any]], drivers: tuple[int, int]) -> list[dict[str, Any]]:
    result = []
    for row in records:
        message = str(row.get("message") or "")
        explicit_driver = row.get("driver_number")
        mentions = [
            driver for driver in drivers
            if explicit_driver == driver or _mentions_driver(message, driver)
        ]
        if mentions:
            result.append({**row, "mentioned_candidate_drivers": mentions})
    return result


def _nearest_by_absolute_time(
    records: list[dict[str, Any]], event_time: datetime, limit: int = 3
) -> list[dict[str, Any]]:
    ordered = sorted(records, key=lambda row: abs((_record_time(row) - event_time).total_seconds()))
    return [_with_offset(row, event_time) for row in ordered[:limit]]


def audit_race_context(v190: dict[str, Any], v195: dict[str, Any]) -> dict[str, Any]:
    transitions = {}
    for row in v195.get("events", []):
        key = (
            int(row["session_key"]),
            str(row["event_date"]),
            int(row["attacker_driver_number"]),
            int(row["defender_driver_number"]),
        )
        transitions[key] = row

    circuit_rows = []
    event_rows = []
    for circuit in v190.get("circuits", []):
        target = str(circuit.get("target"))
        events = circuit.get("sampled_events", [])
        circuit_rows.append({
            "circuit": target,
            "source_status": circuit.get("status"),
            "candidate_event_count": len(events),
        })
        for event in events:
            candidate = event["candidate"]
            event_time = parse_time(str(candidate["date"]))
            attacker = int(candidate["overtaking_driver_number"])
            defender = int(candidate["overtaken_driver_number"])
            key = (int(candidate["session_key"]), str(candidate["date"]), attacker, defender)
            transition = transitions.get(key)

            pit_records = event.get("pit_context_for_pair", [])
            pit_by_driver = {}
            for driver in (attacker, defender):
                driver_stops = [
                    row for row in pit_records
                    if int(row.get("driver_number", -1)) == driver
                ]
                pit_by_driver[str(driver)] = {
                    "stop_count_in_session_context": len(driver_stops),
                    **_nearest_before_after(driver_stops, event_time),
                }

            race_records = event.get("race_control_context_for_pair", [])
            pair_records = _pair_mentions(race_records, (attacker, defender))
            both_pair_records = [
                row for row in pair_records
                if attacker in row["mentioned_candidate_drivers"]
                and defender in row["mentioned_candidate_drivers"]
            ]
            race_context = {
                "session_record_count": len(race_records),
                "records_mentioning_either_candidate_driver": len(pair_records),
                "records_mentioning_both_candidate_drivers": len(both_pair_records),
                "nearest_session_records": _nearest_by_absolute_time(race_records, event_time),
                "nearest_pair_mention_records": _nearest_by_absolute_time(pair_records, event_time),
                "nearest_both_driver_mention_records": _nearest_by_absolute_time(both_pair_records, event_time),
            }

            event_rows.append({
                "circuit": target,
                "event_date": str(candidate["date"]),
                "session_key": int(candidate["session_key"]),
                "attacker_driver_number": attacker,
                "defender_driver_number": defender,
                "source_position_after": candidate.get("position"),
                "longitudinal_status_v195": transition.get("status") if transition else "NO_V195_MATCH",
                "longitudinal_transition_v195": transition.get("transition") if transition else None,
                "longitudinal_gap_before_m": (
                    transition.get("immediately_before", {}).get("attacker_minus_defender_gap_m")
                    if transition else None
                ),
                "longitudinal_gap_after_m": (
                    transition.get("immediately_after", {}).get("attacker_minus_defender_gap_m")
                    if transition else None
                ),
                "pit_context": pit_by_driver,
                "race_control_context": race_context,
                "capture_window": event.get("capture_window_utc"),
                "pass_confirmed": False,
                "status": "CONTEXT_JOINED" if transition else "CONTEXT_JOINED_WITHOUT_LONGITUDINAL_MATCH",
            })

    status_counts: dict[str, int] = {}
    transition_counts: dict[str, int] = {}
    nearest_pit_abs_offsets = []
    for row in event_rows:
        status_counts[row["status"]] = status_counts.get(row["status"], 0) + 1
        transition = row.get("longitudinal_transition_v195")
        if transition:
            transition_counts[transition] = transition_counts.get(transition, 0) + 1
        for pit_row in row["pit_context"].values():
            offsets = [
                abs(pit_row[key]["seconds_from_candidate_event"])
                for key in ("nearest_before_or_at", "nearest_after_or_at")
                if pit_row.get(key) is not None
            ]
            if offsets:
                nearest_pit_abs_offsets.append(min(offsets))
    pit_stats = {
        "count": len(nearest_pit_abs_offsets),
        "minimum": round(min(nearest_pit_abs_offsets), 3) if nearest_pit_abs_offsets else None,
        "median": round(statistics.median(nearest_pit_abs_offsets), 3) if nearest_pit_abs_offsets else None,
        "maximum": round(max(nearest_pit_abs_offsets), 3) if nearest_pit_abs_offsets else None,
    }
    return {
        "schema": "V196_PIT_RACE_CONTROL_CONTEXT_V1",
        "sources": {
            "v190_workflow_run_id": 51921943826,
            "v190_artifact_id": 17902446818,
            "v195_workflow_run_id": 51932125806,
            "v195_artifact_id": 17905412907,
        },
        "method": {
            "pit_context": "nearest recorded stop before/at and after/at candidate per driver; signed offsets retained",
            "race_control_context": "nearest session messages and nearest messages mentioning either/both candidate drivers",
            "time_thresholds": None,
            "classification_thresholds": None,
            "promotion_policy": "CONTEXT_ONLY; pass_confirmed is always false",
        },
        "summary": {
            "circuits": len(circuit_rows),
            "candidate_events": len(event_rows),
            "status_counts": status_counts,
            "events_with_session_pit_stop_for_pair": sum(
                any(value["stop_count_in_session_context"] for value in row["pit_context"].values())
                for row in event_rows
            ),
            "events_with_session_race_control_mention_either_driver": sum(
                row["race_control_context"]["records_mentioning_either_candidate_driver"] > 0
                for row in event_rows
            ),
            "events_with_session_race_control_mention_both_drivers": sum(
                row["race_control_context"]["records_mentioning_both_candidate_drivers"] > 0
                for row in event_rows
            ),
            "nearest_pit_stop_absolute_offset_seconds": pit_stats,
            "longitudinal_transition_counts": transition_counts,
            "confirmed_passes": 0,
        },
        "circuits": circuit_rows,
        "events": event_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v190", type=Path, required=True)
    parser.add_argument("--v195", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("V196/pit_race_control_context_v196.json"))
    args = parser.parse_args()
    v190 = json.loads(args.v190.read_text(encoding="utf-8"))
    v195 = json.loads(args.v195.read_text(encoding="utf-8"))
    result = audit_race_context(v190, v195)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
