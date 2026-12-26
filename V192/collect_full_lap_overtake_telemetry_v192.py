from __future__ import annotations

"""V192: collect full-lap GPS and position evidence around V190 overtake candidates.

This collector does not classify passes. It resolves each event to the actual
lap records for both drivers, then retrieves un-interpolated full-lap location
and position samples. Missing lap matches and sparse feeds remain explicit.
"""

import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import requests

from V189.collect_race_overtake_evidence_v189 import Client


def parse_utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"Timestamp must include timezone: {value}")
    return parsed.astimezone(timezone.utc)


def iso_utc(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="microseconds")


def select_lap_for_event(
    laps: list[dict[str, Any]], driver_number: int, event_date: str,
    boundary_tolerance_s: float = 2.0,
) -> dict[str, Any] | None:
    """Find the driver's lap whose measured time interval contains the event."""
    moment = parse_utc(event_date)
    candidates = []
    for lap in laps:
        if int(lap.get("driver_number", -1)) != driver_number:
            continue
        if lap.get("date_start") is None or lap.get("lap_duration") is None:
            continue
        start = parse_utc(str(lap["date_start"]))
        duration = float(lap["lap_duration"])
        if duration <= 0:
            continue
        end = start + timedelta(seconds=duration)
        offset = (moment - start).total_seconds()
        if -boundary_tolerance_s <= offset <= duration + boundary_tolerance_s:
            distance = 0.0 if 0 <= offset <= duration else min(abs(offset), abs(offset-duration))
            candidates.append((distance, abs(offset), lap, start, end, offset))
    if not candidates:
        return None
    _, _, lap, start, end, offset = min(candidates, key=lambda x: (x[0], x[1]))
    return {
        "driver_number": driver_number,
        "lap_number": int(lap["lap_number"]),
        "date_start": iso_utc(start),
        "lap_duration_s": float(lap["lap_duration"]),
        "event_offset_from_lap_start_s": round(offset, 6),
        "event_inside_lap_interval": 0 <= offset <= float(lap["lap_duration"]),
        "is_pit_out_lap": lap.get("is_pit_out_lap"),
        "date_end_estimated_from_lap_duration": iso_utc(end),
        "matching_method": "OPENF1_LAPS_DATE_START_PLUS_LAP_DURATION",
    }


def _ordered_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(records, key=lambda row: parse_utc(str(row["date"])))


def _get_driver_laps(client: Client, session_key: int, driver: int) -> list[dict[str, Any]]:
    """Treat OpenF1's 404 for an empty filtered result as no lap records.

    Other HTTP errors (including rate limits and server errors) still fail the
    collection so an incomplete response can never masquerade as valid data.
    """
    try:
        return client.get("laps", {"session_key": session_key, "driver_number": driver})
    except requests.HTTPError as exc:
        response = getattr(exc, "response", None)
        if response is not None and response.status_code == 404:
            return []
        raise


def collect_full_lap_evidence(
    client: Client,
    v190: dict[str, Any],
    *,
    boundary_tolerance_s: float = 2.0,
    padding_s: float = 1.0,
    minimum_location_samples: int = 20,
) -> dict[str, Any]:
    if boundary_tolerance_s < 0 or padding_s < 0 or minimum_location_samples < 2:
        raise ValueError("Invalid V192 quality limits")
    circuits_out = []
    lap_cache: dict[tuple[int, int, int], dict[str, Any]] = {}
    driver_laps_cache: dict[tuple[int, int], list[dict[str, Any]]] = {}
    location_cache: dict[tuple[int, int, int], list[dict[str, Any]]] = {}
    position_cache: dict[tuple[int, int, int], list[dict[str, Any]]] = {}

    for circuit in v190.get("circuits", []):
        if circuit.get("status") != "SAMPLED":
            circuits_out.append({
                "target": circuit.get("target"),
                "status": "NO_RACE_SESSION_IN_V190_SOURCE",
                "events": [],
            })
            continue

        session = circuit["session"]
        session_key = int(session["session_key"])
        events_out = []

        for event in circuit.get("sampled_events", []):
            candidate = event["candidate"]
            event_date = str(candidate["date"])
            pair = (
                int(candidate["overtaking_driver_number"]),
                int(candidate["overtaken_driver_number"]),
            )
            driver_laps: dict[str, Any] = {}
            missing = []
            for driver in pair:
                driver_cache_key = (session_key, driver)
                if driver_cache_key not in driver_laps_cache:
                    # Filter by driver: a full-race session can exceed the API's
                    # default page size when all drivers' laps are requested.
                    driver_laps_cache[driver_cache_key] = _get_driver_laps(
                        client, session_key, driver
                    )
                selected = select_lap_for_event(
                    driver_laps_cache[driver_cache_key], driver, event_date,
                    boundary_tolerance_s
                )
                driver_laps[str(driver)] = selected
                if selected is None:
                    missing.append(driver)

            if missing:
                events_out.append({
                    "candidate": candidate,
                    "status": "NO_LAP_MATCH_FOR_EVENT_TIMESTAMP",
                    "missing_driver_numbers": missing,
                    "driver_laps": driver_laps,
                    "location_samples_by_driver": {},
                    "position_samples_by_driver": {},
                })
                continue

            location_by_driver: dict[str, list[dict[str, Any]]] = {}
            position_by_driver: dict[str, list[dict[str, Any]]] = {}
            for driver in pair:
                lap_meta = driver_laps[str(driver)]
                lap_number = int(lap_meta["lap_number"])
                cache_key = (session_key, driver, lap_number)
                start = parse_utc(lap_meta["date_start"])
                end = parse_utc(lap_meta["date_end_estimated_from_lap_duration"])
                query_start = iso_utc(start - timedelta(seconds=padding_s))
                query_end = iso_utc(end + timedelta(seconds=padding_s))

                if cache_key not in location_cache:
                    raw = client.get("location", {
                        "session_key": session_key,
                        "driver_number": driver,
                        "date>": query_start,
                        "date<": query_end,
                    })
                    location_cache[cache_key] = _ordered_records(raw)
                if cache_key not in position_cache:
                    raw = client.get("position", {
                        "session_key": session_key,
                        "driver_number": driver,
                        "date>": query_start,
                        "date<": query_end,
                    })
                    position_cache[cache_key] = _ordered_records(raw)

                location_by_driver[str(driver)] = location_cache[cache_key]
                position_by_driver[str(driver)] = position_cache[cache_key]

            location_counts = {k: len(v) for k, v in location_by_driver.items()}
            position_counts = {k: len(v) for k, v in position_by_driver.items()}
            enough_location = all(
                count >= minimum_location_samples for count in location_counts.values()
            )
            events_out.append({
                "candidate": candidate,
                "status": "FULL_LAP_SAMPLES_COLLECTED" if enough_location else "SPARSE_FULL_LAP_LOCATION",
                "driver_laps": driver_laps,
                "query_padding_s": padding_s,
                "location_sample_count_by_driver": location_counts,
                "position_sample_count_by_driver": position_counts,
                "location_samples_by_driver": location_by_driver,
                "position_samples_by_driver": position_by_driver,
                "quality": {
                    "both_drivers_have_minimum_location_samples": enough_location,
                    "location_interpolated": False,
                    "position_interpolated": False,
                    "lap_number_source": "OPENF1_LAPS_ENDPOINT",
                },
            })

        circuits_out.append({
            "target": circuit.get("target"),
            "status": "COLLECTED",
            "session": session,
            "event_count": len(events_out),
            "events": events_out,
        })

    all_events = [e for c in circuits_out for e in c.get("events", [])]
    return {
        "schema": "V192_FULL_LAP_OVERTAKE_TELEMETRY_V1",
        "source": "OpenF1 historical laps, location and position endpoints",
        "year": int(v190.get("year", 2024)),
        "input_schema": v190.get("schema"),
        "input_sampled_candidate_count": int(v190.get("sampled_candidate_count", 0)),
        "candidate_event_count": len(all_events),
        "full_lap_location_samples": sum(
            sum(e.get("location_sample_count_by_driver", {}).values()) for e in all_events
        ),
        "full_lap_position_samples": sum(
            sum(e.get("position_sample_count_by_driver", {}).values()) for e in all_events
        ),
        "status_counts": {
            status: sum(e.get("status") == status for e in all_events)
            for status in (
                "FULL_LAP_SAMPLES_COLLECTED",
                "SPARSE_FULL_LAP_LOCATION",
                "NO_LAP_MATCH_FOR_EVENT_TIMESTAMP",
            )
        },
        "circuits": circuits_out,
        "promotion_policy": (
            "FULL_LAP_GPS_AND_POSITION_ARE_RAW_EVIDENCE_ONLY; NO_PASS_IS_CONFIRMED "
            "UNTIL TRACK_PROJECTION, DIRECTION, PIT_AND_RACE_CONTROL_CHECKS PASS"
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("V190/overtake_telemetry_context_v190.json"))
    parser.add_argument("--output", type=Path, default=Path("V192/full_lap_overtake_telemetry_v192.json"))
    args = parser.parse_args()
    source = json.loads(args.input.read_text(encoding="utf-8"))
    result = collect_full_lap_evidence(Client(), source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in (
        "year", "input_sampled_candidate_count", "candidate_event_count",
        "full_lap_location_samples", "full_lap_position_samples",
        "status_counts", "promotion_policy",
    )}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
