from __future__ import annotations

"""V205: inspect rank reversals immediately after session start.

The report is descriptive only. It preserves source timestamps and raw feeds,
does not infer an on-track pass, and does not introduce a classification rule.
"""

import argparse
import json
from datetime import datetime
from pathlib import Path
from statistics import median
from typing import Any


def parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"Timestamp without timezone: {value}")
    return parsed


def seconds_between(later: str, earlier: str) -> float:
    return round((parse_time(later) - parse_time(earlier)).total_seconds(), 6)


def nearest_rows(rows: list[dict[str, Any]], target: datetime) -> dict[str, Any]:
    # API payload order is not a chronology guarantee: sort explicitly before
    # selecting the nearest samples on either side of the target timestamp.
    ordered = sorted(rows, key=lambda row: parse_time(str(row["date"])))
    before = [r for r in ordered if parse_time(str(r["date"])) <= target]
    after = [r for r in ordered if parse_time(str(r["date"])) >= target]
    def compact(row: dict[str, Any] | None) -> dict[str, Any] | None:
        if row is None:
            return None
        return {
            key: row.get(key)
            for key in ("date", "speed", "throttle", "brake", "n_gear", "drs", "position")
            if key in row
        }
    return {
        "before_or_at": compact(before[-1] if before else None),
        "after_or_at": compact(after[0] if after else None),
    }


def _event_key(circuit: str, candidate: dict[str, Any]) -> tuple[Any, ...]:
    return (
        circuit,
        str(candidate["date"]),
        int(candidate["overtaking_driver_number"]),
        int(candidate["overtaken_driver_number"]),
    )


def build_start_phase_review(
    v190: dict[str, Any],
    v192: dict[str, Any],
    v204: dict[str, Any],
    *,
    race_control_window_s: float = 60.0,
) -> dict[str, Any]:
    if race_control_window_s < 0:
        raise ValueError("race_control_window_s must be non-negative")

    source_events: dict[tuple[Any, ...], dict[str, Any]] = {}
    for circuit in v190.get("circuits", []):
        for event in circuit.get("sampled_events", []):
            source_events[_event_key(circuit["target"], event["candidate"])] = event

    gps_events: dict[tuple[Any, ...], dict[str, Any]] = {}
    for circuit in v192.get("circuits", []):
        for event in circuit.get("events", []):
            gps_events[_event_key(circuit["target"], event["candidate"])] = event

    cases = []
    for diagnostic in v204.get("events", []):
        if diagnostic.get("position_order_changed_at_next_snapshot") is not True:
            continue
        key = (
            diagnostic["circuit"],
            diagnostic["event_date"],
            int(diagnostic["attacker_driver_number"]),
            int(diagnostic["defender_driver_number"]),
        )
        source = source_events.get(key)
        if source is None:
            cases.append({
                "circuit": diagnostic["circuit"],
                "event_date": diagnostic["event_date"],
                "status": "MISSING_V190_SOURCE_EVENT",
                "pass_confirmed": False,
            })
            continue

        candidate = source["candidate"]
        target = parse_time(str(candidate["date"]))
        attacker = int(candidate["overtaking_driver_number"])
        defender = int(candidate["overtaken_driver_number"])
        drivers = (attacker, defender)

        rc_rows = source.get("race_control_context_for_pair", [])
        start_rows = [
            row for row in rc_rows
            if row.get("category") == "SessionStatus"
            and str(row.get("message", "")).upper() == "SESSION STARTED"
            and row.get("date") is not None
        ]
        start_row = min(start_rows, key=lambda row: abs(seconds_between(str(candidate["date"]), str(row["date"])))) if start_rows else None
        start_offset = (
            seconds_between(str(candidate["date"]), str(start_row["date"]))
            if start_row else None
        )

        local_rc = []
        for row in rc_rows:
            delta = seconds_between(str(row["date"]), str(candidate["date"]))
            if abs(delta) <= race_control_window_s:
                local_rc.append({
                    "seconds_from_candidate": delta,
                    "date": row.get("date"),
                    "category": row.get("category"),
                    "flag": row.get("flag"),
                    "scope": row.get("scope"),
                    "sector": row.get("sector"),
                    "driver_number": row.get("driver_number"),
                    "message": row.get("message"),
                })
        local_rc.sort(key=lambda row: row["seconds_from_candidate"])

        pit_rows = []
        for row in source.get("pit_context_for_pair", []):
            driver = int(row.get("driver_number", -1))
            if driver not in drivers or not row.get("date"):
                continue
            pit_rows.append({
                "driver_number": driver,
                "date": row["date"],
                "lap_number": row.get("lap_number"),
                "pit_duration_s": row.get("pit_duration"),
                "seconds_from_candidate": seconds_between(str(row["date"]), str(candidate["date"])),
            })
        pit_rows.sort(key=lambda row: abs(row["seconds_from_candidate"]))

        position_rows = source.get("position_samples_by_driver", {})
        car_rows = source.get("car_data_samples_by_driver", {})
        position_chronology = {}
        car_context = {}
        for driver in drivers:
            rows = sorted(
                position_rows.get(str(driver), []),
                key=lambda row: parse_time(str(row["date"])),
            )
            position_chronology[str(driver)] = [
                {"date": row["date"], "position": row.get("position")}
                for row in rows
            ]
            car_context[str(driver)] = nearest_rows(car_rows.get(str(driver), []), target)

        gps = gps_events.get(key)
        laps = gps.get("driver_laps", {}) if gps else {}
        diagnostic_gps = diagnostic.get("event_gps_bracket")
        cases.append({
            "circuit": diagnostic["circuit"],
            "session_key": int(candidate["session_key"]),
            "meeting_key": int(candidate["meeting_key"]),
            "candidate_date": str(candidate["date"]),
            "candidate_position_field": candidate.get("position"),
            "attacker_driver_number": attacker,
            "defender_driver_number": defender,
            "event_position_snapshot": diagnostic.get("event_position_snapshot"),
            "first_following_position_snapshot": diagnostic.get("first_following_position_snapshot"),
            "rank_order_changed": True,
            "seconds_after_session_started": start_offset,
            "session_start_message": start_row,
            "position_chronology": position_chronology,
            "car_data_nearest_samples": car_context,
            "race_control_within_window": local_rc,
            "nearest_pit_events_for_pair": pit_rows[:4],
            "gps_collection_status": gps.get("status") if gps else "NO_V192_EVENT_MATCH",
            "driver_laps": laps,
            "gps_event_bracket": diagnostic_gps,
            "v190_on_track_status": source.get("on_track_status"),
            "interpretation": "START_PHASE_RANK_REVERSAL_REQUIRES_MANUAL_REVIEW",
            "pass_confirmed": False,
        })

    offsets = [
        float(case["seconds_after_session_started"])
        for case in cases if case.get("seconds_after_session_started") is not None
    ]
    return {
        "schema": "V205_START_PHASE_RANK_REVERSAL_REVIEW_V1",
        "inputs": {
            "v190_schema": v190.get("schema"),
            "v192_schema": v192.get("schema"),
            "v204_schema": v204.get("schema"),
        },
        "method": {
            "case_selection": "V204 events where position_order_changed_at_next_snapshot is true",
            "session_start": "exact V190 Race Control SessionStatus message SESSION STARTED",
            "race_control_context_window_seconds": race_control_window_s,
            "pit_context": "nearest recorded pit events for the two drivers; all time deltas retained",
            "car_data": "nearest recorded samples before/at and after/at candidate timestamp",
            "thresholds": None,
            "pass_confirmation": False,
        },
        "summary": {
            "rank_reversal_cases": len(cases),
            "cases_with_session_start_timestamp": sum(c.get("seconds_after_session_started") is not None for c in cases),
            "session_start_offset_min_s": round(min(offsets), 6) if offsets else None,
            "session_start_offset_median_s": round(median(offsets), 6) if offsets else None,
            "session_start_offset_max_s": round(max(offsets), 6) if offsets else None,
            "cases_with_gps_lap_match": sum(c.get("gps_collection_status") == "FULL_LAP_SAMPLES_COLLECTED" for c in cases),
            "confirmed_passes": 0,
        },
        "cases": cases,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v190", type=Path, required=True)
    parser.add_argument("--v192", type=Path, required=True)
    parser.add_argument("--v204", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("V205/start_phase_rank_reversal_review_v205.json"))
    args = parser.parse_args()
    inputs = [json.loads(path.read_text(encoding="utf-8")) for path in (args.v190, args.v192, args.v204)]
    result = build_start_phase_review(*inputs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
