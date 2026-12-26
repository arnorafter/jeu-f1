from __future__ import annotations

"""V190: correlate a bounded sample of OpenF1 overtake candidates with raw telemetry.

All records remain evidence context only. OpenF1 location has no lateral placement,
and the overtake feed may include pit/penalty position changes; this module never
labels a candidate as a confirmed on-track pass.
"""
import argparse
import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from V189.collect_race_overtake_evidence_v189 import Client, TARGETS, match_circuit

SAMPLE_PER_CIRCUIT = 3
WINDOW_SECONDS = 3.0
YEAR = 2024


def iso_utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"Timestamp must include timezone: {value}")
    return parsed.astimezone(timezone.utc)


def window_for(event_date: str, seconds: float = WINDOW_SECONDS) -> tuple[str, str]:
    moment = iso_utc(event_date)
    delta = timedelta(seconds=seconds)
    return ((moment - delta).isoformat(timespec="microseconds"),
            (moment + delta).isoformat(timespec="microseconds"))


def driver_pair(event: dict[str, Any]) -> tuple[int, int]:
    return (int(event["overtaking_driver_number"]), int(event["overtaken_driver_number"]))


def records_for_pair(records: list[dict[str, Any]], pair: tuple[int, int]) -> dict[str, list[dict[str, Any]]]:
    return {str(driver): [r for r in records if int(r.get("driver_number", -1)) == driver]
            for driver in pair}


def correlate(client: Client, year: int = YEAR, sample_per_circuit: int = SAMPLE_PER_CIRCUIT) -> dict[str, Any]:
    if sample_per_circuit < 1:
        raise ValueError("sample_per_circuit must be >= 1")
    sessions = client.get("sessions", {"year": year, "session_name": "Race"})
    chosen: dict[str, dict[str, Any]] = {}
    for session in sessions:
        if session.get("is_cancelled"):
            continue
        target = match_circuit(session)
        if target is not None:
            if target in chosen:
                raise ValueError(f"Duplicate race session for {target}")
            chosen[target] = session

    circuits = []
    total_candidates = 0
    total_location = 0
    total_car_data = 0
    for target in TARGETS:
        session = chosen.get(target)
        if session is None:
            circuits.append({"target": target, "status": "NO_RACE_SESSION_IN_SOURCE", "sampled_events": []})
            continue
        key = session["session_key"]
        overtakes = client.get("overtakes", {"session_key": key})
        pits = client.get("pit", {"session_key": key})
        controls = client.get("race_control", {"session_key": key})
        ordered = sorted(overtakes, key=lambda x: str(x.get("date", "")))
        selected = ordered[:sample_per_circuit]
        sampled = []
        for event in selected:
            if any(event.get(k) is None for k in ("date", "overtaking_driver_number", "overtaken_driver_number", "position")):
                raise ValueError(f"Incomplete overtake candidate in session {key}: {event}")
            pair = driver_pair(event)
            start, end = window_for(event["date"])
            params = [("session_key", key), ("driver_number", pair[0]),
                      ("driver_number", pair[1]), ("date>", start), ("date<", end)]
            position = client.get("position", params)
            location = client.get("location", params)
            car_data = client.get("car_data", params)
            position_pair = records_for_pair(position, pair)
            location_pair = records_for_pair(location, pair)
            car_pair = records_for_pair(car_data, pair)
            pair_pits = [x for x in pits if int(x.get("driver_number", -1)) in pair]
            pair_controls = [x for x in controls
                             if x.get("driver_number") is None or int(x.get("driver_number", -1)) in pair]
            sampled.append({
                "candidate": event,
                "capture_window_utc": {"start": start, "end": end,
                                       "half_width_seconds": WINDOW_SECONDS,
                                       "purpose": "LOCAL_TELEMETRY_CAPTURE_ONLY_NOT_A_PASS_THRESHOLD"},
                "position_samples_by_driver": position_pair,
                "location_samples_by_driver": location_pair,
                "car_data_samples_by_driver": car_pair,
                "pit_context_for_pair": pair_pits,
                "race_control_context_for_pair": pair_controls,
                "coverage": {
                    "position_both_drivers_present": all(position_pair[str(d)] for d in pair),
                    "location_both_drivers_present": all(location_pair[str(d)] for d in pair),
                    "car_data_both_drivers_present": all(car_pair[str(d)] for d in pair),
                },
                "on_track_status": "UNCLASSIFIED_REQUIRES_MANUAL_AND_GEOMETRIC_REVIEW",
                "limitations": [
                    "Position changes corroborate classification context but do not by themselves exclude pit/penalty changes.",
                    "OpenF1 location coordinates are approximate and do not provide lateral placement.",
                    "No track map projection, lateral ordering, or pass geometry is inferred.",
                ],
            })
            total_candidates += 1
            total_location += len(location)
            total_car_data += len(car_data)
        circuits.append({
            "target": target, "status": "SAMPLED",
            "session": {k: session.get(k) for k in ("session_key", "meeting_key", "circuit_short_name", "location", "year")},
            "feed_candidate_count": len(overtakes),
            "sampled_event_count": len(sampled),
            "sampling": "FIRST_CHRONOLOGICAL_CANDIDATES_ONLY_NOT_EXHAUSTIVE",
            "sampled_events": sampled,
        })
    return {
        "schema": "V190_OVERTAKE_TELEMETRY_CORRELATION_V1",
        "source": "OpenF1 historical API",
        "year": year,
        "sample_per_circuit": sample_per_circuit,
        "capture_half_width_seconds": WINDOW_SECONDS,
        "matched_race_sessions": len(chosen),
        "sampled_candidate_count": total_candidates,
        "location_sample_count": total_location,
        "car_data_sample_count": total_car_data,
        "circuits": circuits,
        "promotion_policy": "NO_CANDIDATE_IS_CONFIRMED_AS_ON_TRACK_BY_THIS_SAMPLE",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--year", type=int, default=YEAR)
    parser.add_argument("--sample-per-circuit", type=int, default=SAMPLE_PER_CIRCUIT)
    parser.add_argument("--output", type=Path, default=Path("V190/overtake_telemetry_context_v190.json"))
    args = parser.parse_args()
    result = correlate(Client(), args.year, args.sample_per_circuit)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("year", "matched_race_sessions", "sampled_candidate_count",
                                             "location_sample_count", "car_data_sample_count",
                                             "promotion_policy")}, ensure_ascii=False, indent=2))
    for circuit in result["circuits"]:
        if circuit["status"] == "SAMPLED":
            print(f'{circuit["target"]}: feed={circuit["feed_candidate_count"]}, sampled={circuit["sampled_event_count"]}')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
