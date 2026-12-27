from __future__ import annotations

import argparse
import csv
import gzip
from datetime import datetime, timedelta
import json
import re
import sys
import time
from pathlib import Path
from typing import Any

import requests

from V140.f1_qualifying_telemetry_inventory_v140 import build_qualifying_telemetry_inventory_v140

BASE = "https://api.openf1.org/v1"
YEAR = 2024
REQUEST_GAP_S = 2.1

# Strict meeting/circuit aliases. In particular, "United States" is NOT
# sufficient to identify Austin: Miami must never be accepted as COTA.
TARGETS = {
    "Abu Dhabi": {"circuit": ["yasmarina"], "location": ["abudhabi"], "meeting": ["abudhabigrandprix"]},
    "Mexico": {"circuit": ["rodriguez", "mexicocity"], "location": ["mexicocity"], "meeting": ["mexicocitygrandprix"]},
    "Canada": {"circuit": ["villeneuve", "montreal"], "location": ["montreal"], "meeting": ["canadiangrandprix"]},
    "Brazil": {"circuit": ["interlagos"], "location": ["saopaulo"], "meeting": ["saopaulograndprix"]},
    "Australia": {"circuit": ["albertpark"], "location": ["melbourne"], "meeting": ["australiangrandprix"]},
    "Monza": {"circuit": ["monza"], "location": ["monza"], "meeting": ["italiangrandprix"]},
    "Imola": {"circuit": ["imola"], "location": ["imola"], "meeting": ["emiliaromagnagrandprix"]},
    "Barcelona": {"circuit": ["catalunya"], "location": ["montmelo"], "meeting": ["spanishgrandprix"]},
    "Austria": {"circuit": ["redbullring", "spielberg"], "location": ["spielberg"], "meeting": ["austriangrandprix"]},
    "Zandvoort": {"circuit": ["zandvoort"], "location": ["zandvoort"], "meeting": ["dutchgrandprix"]},
    "Japan": {"circuit": ["suzuka"], "location": ["suzuka"], "meeting": ["japanesegrandprix"]},
    "Austin": {"circuit": ["cota", "circuitoftheamericas", "americas"], "location": ["austin"], "meeting": ["unitedstatesgrandprix"]},
    "China": {"circuit": ["shanghai"], "location": ["shanghai"], "meeting": ["chinesegrandprix"]},
}

V140_CIRCUIT_NAMES = {
    "Abu Dhabi": "Abu Dhabi",
    "Mexico": "Mexique",
    "Canada": "Canada",
    "Brazil": "Brésil",
    "Australia": "Australie",
    "Monza": "Monza",
    "Imola": "Imola",
    "Barcelona": "Espagne",
    "Austria": "Autriche",
    "Zandvoort": "Zandvoort",
    "Japan": "Japon",
    "Austin": "États-Unis (COTA)",
    "China": "Chine",
}


def norm(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(value or "").lower())


def session_label(session: dict[str, Any]) -> str:
    """Stable human-readable label; OpenF1 sessions may omit meeting_name."""
    meeting = session.get("meeting_name")
    if meeting:
        return str(meeting)
    circuit = session.get("circuit_short_name") or "Unknown circuit"
    location = session.get("location")
    return f"{circuit} — {location}" if location else str(circuit)


def select_reference_laps_v180(target: str, laps: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Select the exact six dry driver/lap references validated by V140.

    Never substitute a different driver's fastest lap: a missing reference
    aborts the collection rather than silently admitting a wet/other-session lap.
    """
    if target not in V140_CIRCUIT_NAMES:
        raise ValueError(f"No V140 dry-lap mapping for target {target!r}")
    inventory = build_qualifying_telemetry_inventory_v140()
    circuit_name = V140_CIRCUIT_NAMES[target]
    circuit = next((row for row in inventory["circuits"] if row["circuit"] == circuit_name), None)
    if circuit is None:
        raise ValueError(f"V140 dry-lap inventory is missing {circuit_name!r}")
    references = circuit["selected_laps"]
    if len(references) != 6 or len({row["driver_number"] for row in references}) != 6:
        raise ValueError(f"V140 must provide six distinct dry-lap references for {circuit_name}")
    selected = []
    for reference in references:
        matches = [
            row for row in laps
            if int(row.get("driver_number", -1)) == int(reference["driver_number"])
            and int(row.get("lap_number", -1)) == int(reference["lap_number"])
        ]
        if len(matches) != 1:
            raise RuntimeError(
                f"V180 {target}: expected exactly one V140 dry lap "
                f"driver={reference['driver_number']} lap={reference['lap_number']}, found {len(matches)}"
            )
        lap = dict(matches[0])
        if lap.get("is_pit_out_lap") is True:
            raise RuntimeError(f"V180 {target}: V140 reference unexpectedly marked as pit-out")
        duration = lap.get("lap_duration")
        start = lap.get("date_start")
        if duration is None or start is None:
            raise RuntimeError(f"V180 {target}: V140 reference has no duration or date_start")
        duration = float(duration)
        if abs(duration - float(reference["lap_s"])) > 0.001:
            raise RuntimeError(
                f"V180 {target}: V140 duration mismatch for driver={reference['driver_number']} "
                f"lap={reference['lap_number']}: OpenF1={duration:.3f}s V140={float(reference['lap_s']):.3f}s"
            )
        start_dt = datetime.fromisoformat(str(start).replace("Z", "+00:00"))
        lap["_derived_date_end"] = (start_dt + timedelta(seconds=duration)).isoformat()
        selected.append(lap)
    return selected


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
            if response.status_code == 422:
                detail = response.text[:1200]
                response.close()
                raise RuntimeError(f"OpenF1 {endpoint} HTTP 422 for {params}: {detail}")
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
        # OpenF1 requires the explicit csv=true query flag for CSV streaming.
        dest.parent.mkdir(parents=True, exist_ok=True)
        query = dict(params)
        query["csv"] = "true"
        response = self.request(endpoint, query, "text/csv,application/json", stream=True)
        temp = dest.with_suffix(dest.suffix + ".part")
        source_bytes = 0
        try:
            with temp.open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", compresslevel=5) as gz:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        gz.write(chunk)
                        source_bytes += len(chunk)
            if source_bytes == 0:
                raise RuntimeError(f"OpenF1 {endpoint} returned an empty CSV")
            with gzip.open(temp, "rb") as check:
                head = check.read(512).decode("utf-8-sig", errors="replace")
            if "<html" in head.lower() or head.lstrip().startswith("{"):
                raise RuntimeError(f"OpenF1 {endpoint} did not return CSV: {head[:160]}")
            temp.replace(dest)
            with gzip.open(dest, "rt", encoding="utf-8-sig", newline="") as stream:
                row_count = max(0, sum(1 for _ in stream) - 1)
            return row_count, dest.stat().st_size
        except Exception:
            if temp.exists():
                temp.unlink()
            raise
        finally:
            response.close()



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
        "selection_rule": "exact six dry driver/lap references from V140; one distinct driver each; OpenF1 lap duration must match V140 within 0.001 s",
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
        driver_names = {str(d.get("driver_number")): d for d in drivers}

        selected = select_reference_laps_v180(target, laps)
        write_json(folder / "drivers.json", drivers)
        write_json(folder / "laps.json", laps)

        selected_rows = []
        total_car = total_loc = total_bytes_car = total_bytes_loc = 0
        for lap in selected:
            driver = str(lap["driver_number"])
            driver_folder = folder / f"driver_{driver}_lap_{lap.get('lap_number')}"
            driver_folder.mkdir(parents=True, exist_ok=True)
            query = {
                "session_key": session_key,
                "driver_number": int(driver),
                "date>": lap["date_start"],
                "date<": lap["_derived_date_end"],
            }
            car_count, car_bytes = client.save_csv_gz("car_data", query, driver_folder / "car_data.csv.gz")
            loc_count, loc_bytes = client.save_csv_gz("location", query, driver_folder / "location.csv.gz")
            total_car += car_count
            total_loc += loc_count
            total_bytes_car += car_bytes
            total_bytes_loc += loc_bytes
            meta = driver_names.get(driver, {})
            selected_rows.append({
                "driver_number_2024_sample": int(driver),
                "driver_name_2024_sample": meta.get("full_name") or meta.get("name_acronym"),
                "dry_lap_reference_v140": True,
                "lap_number": lap.get("lap_number"),
                "lap_duration_s": float(lap["lap_duration"]),
                "date_start": lap["date_start"],
                "date_end_derived": lap["_derived_date_end"],
                "car_data_samples": car_count,
                "location_samples": loc_count,
                "car_data_bytes": car_bytes,
                "location_bytes": loc_bytes,
            })

        row = {
            "circuit": target,
            "meeting_name": session.get("meeting_name"),
            "meeting_label": session_label(session),
            "meeting_key": session.get("meeting_key"),
            "circuit_key": session.get("circuit_key"),
            "country_code": session.get("country_code"),
            "location": session.get("location"),
            "circuit_short_name": session.get("circuit_short_name"),
            "session_key": session_key,
            "date_start": session.get("date_start"),
            "drivers_in_session": len(drivers),
            "laps_in_session": len(laps),
            "selected_laps": selected_rows,
            "counts": {
                "selected_drivers": len(selected_rows),
                "car_data": total_car,
                "location": total_loc,
            },
            "bytes": {"car_data": total_bytes_car, "location": total_bytes_loc},
            "has_car_data": total_car > 0,
            "has_location": total_loc > 0,
        }
        inventory["circuits"].append(row)
        print(f"{target}: {row['meeting_name']} | session={session_key} | selected={len(selected_rows)} | car_data={total_car} location={total_loc}", flush=True)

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
