from __future__ import annotations

"""V191: public historical lap-position evidence for Hockenheim and Nürburgring.

FastF1's high-frequency F1 feed currently requires unavailable account
authentication in CI. This collector therefore uses Jolpica's public Ergast-
compatible lap timing and pit-stop endpoints. These are lap-boundary position
records, NOT GPS/car telemetry and never confirm an on-track pass.
"""
import argparse
import json
import time
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

import requests

BASE_URL = "https://api.jolpi.ca/ergast/f1/"
PAGE_SIZE = 1000
REQUEST_GAP_SECONDS = 3.0
MAX_RATE_LIMIT_RETRIES = 5
TARGETS = {
    "Germany Hockenheim": {
        "year": 2019, "round": 11, "event": "German Grand Prix",
        "expected_circuit_id": "hockenheimring",
    },
    "Germany Nürburgring": {
        "year": 2020, "round": 11, "event": "Eifel Grand Prix",
        "expected_circuit_id": "nurburgring",
    },
}


class JolpicaClient:
    def __init__(self, gap_seconds: float = REQUEST_GAP_SECONDS):
        self.session = requests.Session()
        self.session.headers["User-Agent"] = "jeu-f1-v191-historical-evidence/1.0"
        self.gap_seconds = gap_seconds
        self.last_request = 0.0

    def get(self, endpoint: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        delay = self.gap_seconds - (time.monotonic() - self.last_request)
        if delay > 0:
            time.sleep(delay)
        response = None
        for attempt in range(MAX_RATE_LIMIT_RETRIES + 1):
            response = self.session.get(urljoin(BASE_URL, endpoint.lstrip("/")),
                                        params=params or {}, timeout=60)
            self.last_request = time.monotonic()
            if response.status_code != 429:
                break
            if attempt >= MAX_RATE_LIMIT_RETRIES:
                response.raise_for_status()
            retry_after = response.headers.get("Retry-After")
            reset_at = response.headers.get("X-RateLimit-Reset")
            if retry_after:
                try:
                    wait_seconds = max(float(retry_after), 1.0)
                except ValueError:
                    wait_seconds = 60.0
            elif reset_at:
                try:
                    wait_seconds = max(float(reset_at) - time.time() + 1.0, 1.0)
                except ValueError:
                    wait_seconds = 60.0
            else:
                wait_seconds = min(30.0 * (2 ** attempt), 300.0)
            time.sleep(wait_seconds)
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict) or "MRData" not in payload:
            raise ValueError(f"Unexpected Jolpica response for {endpoint}")
        return payload


def race_record(payload: dict[str, Any]) -> dict[str, Any]:
    races = payload.get("MRData", {}).get("RaceTable", {}).get("Races", [])
    if len(races) != 1:
        raise ValueError(f"Expected one race metadata record, got {len(races)}")
    return races[0]


def fetch_paginated_race_data(client: JolpicaClient, endpoint: str,
                              collection_name: str) -> list[dict[str, Any]]:
    offset = 0
    all_items: list[dict[str, Any]] = []
    expected_total: int | None = None
    while expected_total is None or offset < expected_total:
        payload = client.get(endpoint, {"limit": PAGE_SIZE, "offset": offset})
        mr = payload["MRData"]
        expected_total = int(mr.get("total", "0"))
        race = race_record(payload)
        items = race.get(collection_name, [])
        if not items:
            if expected_total:
                raise ValueError(f"{endpoint}: no {collection_name} returned at offset {offset}/{expected_total}")
            break
        all_items.extend(items)
        page_limit = int(mr.get("limit", PAGE_SIZE))
        if page_limit < 1:
            raise ValueError(f"{endpoint}: invalid pagination limit {page_limit}")
        offset += page_limit
    if collection_name == "Laps":
        retrieved_total = sum(len(item.get("Timings", [])) for item in all_items)
    else:
        retrieved_total = len(all_items)
    if expected_total is not None and retrieved_total != expected_total:
        raise ValueError(f"{endpoint}: retrieved {retrieved_total} records of {expected_total}")
    return all_items


def position_changes(laps: list[dict[str, Any]], limit: int = 100) -> list[dict[str, Any]]:
    if limit < 1:
        raise ValueError("limit must be >= 1")
    by_lap: dict[int, dict[str, dict[str, str]]] = {}
    for lap in laps:
        lap_no = int(lap["number"])
        for timing in lap.get("Timings", []):
            driver = str(timing["driverId"])
            by_lap.setdefault(lap_no, {})[driver] = {
                "position": str(timing["position"]),
                "lap_time": str(timing.get("time", "")),
            }

    candidates = []
    for lap_no in sorted(by_lap):
        previous = by_lap.get(lap_no - 1, {})
        current = by_lap[lap_no]
        common = sorted(set(previous) & set(current))
        for index, driver_a in enumerate(common):
            for driver_b in common[index + 1:]:
                before_a = int(previous[driver_a]["position"])
                before_b = int(previous[driver_b]["position"])
                after_a = int(current[driver_a]["position"])
                after_b = int(current[driver_b]["position"])
                if (before_a - before_b) * (after_a - after_b) < 0:
                    candidates.append({
                        "lap_number": lap_no,
                        "driver_a": driver_a,
                        "driver_b": driver_b,
                        "positions_previous_lap": {driver_a: before_a, driver_b: before_b},
                        "positions_current_lap": {driver_a: after_a, driver_b: after_b},
                        "lap_times_current_lap": {
                            driver_a: current[driver_a]["lap_time"],
                            driver_b: current[driver_b]["lap_time"],
                        },
                        "status": "UNCLASSIFIED_LAP_BOUNDARY_ORDER_CHANGE_NOT_CONFIRMED_ON_TRACK_PASS",
                    })
                    if len(candidates) >= limit:
                        return candidates
    return candidates


def collect_target(client: JolpicaClient, target: str, config: dict[str, Any],
                   sample_limit: int = 100) -> dict[str, Any]:
    prefix = f'{config["year"]}/{config["round"]}'
    metadata = race_record(client.get(f"{prefix}/results.json", {"limit": 1}))
    circuit = metadata.get("Circuit", {})
    circuit_id = circuit.get("circuitId")
    if circuit_id != config["expected_circuit_id"]:
        raise ValueError(f"{target}: expected circuit {config['expected_circuit_id']}, got {circuit_id}")

    laps = fetch_paginated_race_data(client, f"{prefix}/laps.json", "Laps")
    pit_stops = fetch_paginated_race_data(client, f"{prefix}/pitstops.json", "PitStops")
    candidates = position_changes(laps, sample_limit)
    pit_by_driver_lap = {}
    for stop in pit_stops:
        key = (str(stop.get("driverId")), int(stop.get("lap", 0)))
        pit_by_driver_lap.setdefault(key, []).append({
            "stop": stop.get("stop"), "duration": stop.get("duration"),
            "time": stop.get("time"),
        })
    for candidate in candidates:
        candidate["pit_context"] = {
            driver: {
                "lap_before": pit_by_driver_lap.get((driver, candidate["lap_number"] - 1), []),
                "lap_of_change": pit_by_driver_lap.get((driver, candidate["lap_number"]), []),
            }
            for driver in (candidate["driver_a"], candidate["driver_b"])
        }

    return {
        "target": target,
        "status": "LAP_POSITION_DATA_COLLECTED" if laps else "NO_LAP_POSITION_DATA",
        "source": "Jolpica public historical API (Ergast-compatible)",
        "session": {
            "year": config["year"], "round": config["round"],
            "event": metadata.get("raceName"), "date": metadata.get("date"),
            "circuit_id": circuit_id, "circuit_name": circuit.get("circuitName"),
            "country": circuit.get("Location", {}).get("country"),
        },
        "lap_records": len(laps),
        "pit_stop_records": len(pit_stops),
        "candidate_count": len(candidates),
        "candidates": candidates,
        "limitations": [
            "The source provides lap-boundary order and lap times, not synchronized GPS or car telemetry.",
            "Position inversions may result from pit stops, retirements, penalties, or timing gaps.",
            "No pass location, lateral overlap, speed trace, or DRS state is available in this dataset.",
            "Candidates remain unclassified and cannot calibrate the V92 geometric windows.",
        ],
    }


def collect_all(sample_limit: int = 100, client: JolpicaClient | None = None) -> dict[str, Any]:
    api = client or JolpicaClient()
    circuits = [collect_target(api, target, config, sample_limit)
                for target, config in TARGETS.items()]
    return {
        "schema": "V191_HISTORICAL_LAP_POSITION_EVIDENCE_V2",
        "target_count": len(TARGETS),
        "circuits": circuits,
        "promotion_policy": "NO_LAP_BOUNDARY_ORDER_CHANGE_IS_CONFIRMED_AS_AN_ON_TRACK_PASS",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("V191/missing_circuit_telemetry_v191.json"))
    parser.add_argument("--sample-limit", type=int, default=100)
    args = parser.parse_args()
    result = collect_all(args.sample_limit)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "target_count": result["target_count"],
        "circuits": [{
            "target": circuit["target"], "status": circuit["status"],
            "lap_records": circuit["lap_records"],
            "pit_stop_records": circuit["pit_stop_records"],
            "candidate_count": circuit["candidate_count"],
        } for circuit in result["circuits"]],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
