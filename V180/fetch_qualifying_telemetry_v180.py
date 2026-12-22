from __future__ import annotations

import argparse
import csv
import gzip
import json
import re
import sys
import time
from pathlib import Path
from typing import Any

import requests

BASE = "https://api.openf1.org/v1"
YEAR = 2024
REQUEST_GAP_S = 2.1

# Strict meeting/circuit aliases. In particular, "United States" is NOT
# sufficient to identify Austin: Miami must never be accepted as COTA.
TARGETS = {
    "Abu Dhabi": {"circuit": ["yasmarina"], "location": ["abudhabi"], "meeting": ["abudhabigrandprix"]},
    "Mexico": {"circuit": ["rodriguez", "mexicocity"], "location": ["mexicocity"], "meeting": ["mexicocitygrandprix"]},
    "Canada": {"circuit": ["villeneuve", "montreal"], "location": ["montreal"], "meeting": ["canadiangrandprix"]},
    "Brazil": {"circuit": ["interlagos"], "location": ["saopaulo"], "meeting": ["saopaulogr andprix".replace(" ", "")]},
    "Australia": {"circuit": ["albertpark"], "location": ["melbourne"], "meeting": ["australiangrandprix"]},
    "Imola": {"circuit": ["imola"], "location": ["imola"], "meeting": ["emiliaromagnagrandprix"]},
    "Barcelona": {"circuit": ["catalunya"], "location": ["montmelo"], "meeting": ["spanishgrandprix"]},
    "Austria": {"circuit": ["redbullring", "spielberg"], "location": ["spielberg"], "meeting": ["austriangrandprix"]},
    "Zandvoort": {"circuit": ["zandvoort"], "location": ["zandvoort"], "meeting": ["dutchgrandprix"]},
    "Japan": {"circuit": ["suzuka"], "location": ["suzuka"], "meeting": ["japanesegrandprix"]},
    "Austin": {"circuit": ["cota", "circuitoftheamericas", "americas"], "location": ["austin"], "meeting": ["unitedstatesgrandprix"]},
    "China": {"circuit": ["shanghai"], "location": ["shanghai"], "meeting": ["chinesegrandprix"]},
}


def norm(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(value or "").lower())


def match_target(session: dict[str, Any]) -> str | None:
    meeting = norm(session.get("meeting_name"))
    location = norm(session.get("location"))
    circuit = norm(session.get("circuit_short_name"))

    # Hard exclusion of Miami, including its United States country metadata.
    if "miami" in meeting or "miami" in location or "miami" in circuit:
        return None

    for target, aliases in TARGETS.items():
        if target == "Austin":
            if any(a in circuit for a in aliases["circuit"]):
                return target
            if any(a in location for a in aliases["location"]):
                return target
            if any(a in meeting for a in aliases["meeting"]) and "austin" in location:
                return target
            continue
        if any(a in circuit for a in aliases["circuit"]):
            return target
        if any(a in location for a in aliases["location"]):
            return target
        if any(a in meeting for a in aliases["meeting"]):
            return target
    return None


class OpenF1Client:
    def __init__(self, request_gap_s: float = REQUEST_GAP_S):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "F1-game-circuit-calibration/1.0", "Accept": "application/json"})
        self.request_gap_s = request_gap_s
        self.last_call = 0.0

    def request(self, endpoint: str, params: dict[str, Any], accept: str, stream: bool = False):
        wait = self.request_gap_s - (time.time() - self.last_call)
        if wait > 0:
            time.sleep(wait)
        url = f"{BASE}/{endpoint}"
        for attempt in range(6):
            response = self.session.get(url, params=params, headers={"Accept": accept}, timeout=180, stream=stream)
            self.last_call = time.time()
            if response.status_code == 429:
                retry_after = float(response.headers.get("Retry-After", 0) or 0)
                response.close()
                time.sleep(max(retry_after, 5 * (attempt + 1)))
                continue
            if response.status_code >= 500:
                response.close()
                if attempt == 5:
                    raise RuntimeError(f"OpenF1 {endpoint}: HTTP {response.status_code}")
                time.sleep(3 * (attempt + 1))
                continue
            response.raise_for_status()
            return response
        raise RuntimeError(f"OpenF1 {endpoint}: retries exhausted")

    def get_json(self, endpoint: str, params: dict[str, Any]) -> list[dict[str, Any]]:
        response = self.request(endpoint, params, "application/json", stream=False)
        try:
            payload = response.json()
        finally:
            response.close()
        if not isinstance(payload, list):
            raise ValueError(f"OpenF1 {endpoint} did not return a JSON list")
        return payload

    def save_csv_gz(self, endpoint: str, params: dict[str, Any], dest: Path) -> tuple[int, int]:
        dest.parent.mkdir(parents=True, exist_ok=True)
        response = self.request(endpoint, params, "text/csv", stream=True)
        count = 0
        try:
            content_type = response.headers.get("Content-Type", "").lower()
            if "csv" in content_type:
                iterator = response.iter_lines(decode_unicode=True)
                first = next(iterator, None)
                if first is None:
                    dest.with_suffix(dest.suffix + ".EMPTY").write_text("No records returned", encoding="utf-8")
                    return 0, 0
                with gzip.open(dest, "wt", encoding="utf-8", newline="") as output:
                    output.write(first + "\n")
                    for line in iterator:
                        if line:
                            output.write(line + "\n")
                            count += 1
            else:
                payload = response.json()
                if not payload:
                    dest.with_suffix(dest.suffix + ".EMPTY").write_text("No records returned", encoding="utf-8")
                    return 0, 0
                fields = list(payload[0].keys())
                with gzip.open(dest, "wt", encoding="utf-8", newline="") as output:
                    writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
                    writer.writeheader()
                    writer.writerows(payload)
                count = len(payload)
        finally:
            response.close()
        return count, dest.stat().st_size if dest.exists() else 0


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def fetch_inventory(out_dir: Path, inventory_path: Path) -> dict[str, Any]:
    client = OpenF1Client()
    sessions = client.get_json("sessions", {"year": YEAR, "session_name": "Qualifying"})
    if not sessions:
        raise RuntimeError("No 2024 qualifying sessions returned by OpenF1")

    candidates: dict[str, tuple[int, dict[str, Any]]] = {}
    rejected_miami = []
    for session in sessions:
        target = match_target(session)
        if target is None:
            if "miami" in norm(session.get("meeting_name")) or "miami" in norm(session.get("location")):
                rejected_miami.append(session.get("meeting_name"))
            continue
        circuit = norm(session.get("circuit_short_name"))
        location = norm(session.get("location"))
        meeting = norm(session.get("meeting_name"))
        aliases = TARGETS[target]
        score = 3 if any(a in circuit for a in aliases["circuit"]) else 2 if any(a in location for a in aliases["location"]) else 1
        if target == "Austin" and not ("austin" in location or any(a in circuit for a in aliases["circuit"])):
            continue
        current = candidates.get(target)
        if current is None or score > current[0]:
            candidates[target] = (score, session)

    inventory = {
        "source": "OpenF1 public historical API",
        "year": YEAR,
        "session_name": "Qualifying",
        "target_count": len(TARGETS),
        "circuits": [],
        "missing_targets": [],
        "miami_rejected": sorted(set(rejected_miami)),
        "raw_data_committed": False,
    }
    out_dir.mkdir(parents=True, exist_ok=True)

    for target in TARGETS:
        if target not in candidates:
            inventory["missing_targets"].append(target)
            continue
        session = candidates[target][1]
        session_key = session["session_key"]
        slug = re.sub(r"[^a-z0-9]+", "_", target.lower()).strip("_")
        folder = out_dir / slug
        folder.mkdir(parents=True, exist_ok=True)
        write_json(folder / "session.json", {"target": target, **session})

        drivers = client.get_json("drivers", {"session_key": session_key})
        laps = client.get_json("laps", {"session_key": session_key})
        driver_count, driver_bytes = client.save_csv_gz("drivers", {"session_key": session_key}, folder / "drivers.csv.gz")
        lap_count, lap_bytes = client.save_csv_gz("laps", {"session_key": session_key}, folder / "laps.csv.gz")
        car_count, car_bytes = client.save_csv_gz("car_data", {"session_key": session_key}, folder / "car_data.csv.gz")
        loc_count, loc_bytes = client.save_csv_gz("location", {"session_key": session_key}, folder / "location.csv.gz")

        row = {
            "circuit": target,
            "meeting_name": session.get("meeting_name"),
            "location": session.get("location"),
            "circuit_short_name": session.get("circuit_short_name"),
            "session_key": session_key,
            "date_start": session.get("date_start"),
            "counts": {
                "drivers": len(drivers),
                "laps": len(laps),
                "drivers_csv": driver_count,
                "laps_csv": lap_count,
                "car_data": car_count,
                "location": loc_count,
            },
            "bytes": {
                "drivers": driver_bytes,
                "laps": lap_bytes,
                "car_data": car_bytes,
                "location": loc_bytes,
            },
            "has_car_data": car_count > 0,
            "has_location": loc_count > 0,
        }
        inventory["circuits"].append(row)
        print(f"{target}: {row['meeting_name']} | session={session_key} | laps={lap_count} car_data={car_count} location={loc_count}", flush=True)

    inventory["circuits"].sort(key=lambda row: list(TARGETS).index(row["circuit"]))
    inventory_path.parent.mkdir(parents=True, exist_ok=True)
    write_json(inventory_path, inventory)
    return inventory


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("/tmp/openf1_qualifying_2024_12_circuits"))
    parser.add_argument("--inventory", type=Path, default=Path("V180/telemetry_inventory_v180.json"))
    args = parser.parse_args()
    inventory = fetch_inventory(args.out, args.inventory)
    print(json.dumps({
        "circuits_found": len(inventory["circuits"]),
        "missing_targets": inventory["missing_targets"],
        "miami_rejected": inventory["miami_rejected"],
        "car_data_circuits": [x["circuit"] for x in inventory["circuits"] if x["has_car_data"]],
        "location_circuits": [x["circuit"] for x in inventory["circuits"] if x["has_location"]],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"V180 ERROR: {exc!r}", file=sys.stderr)
        raise
