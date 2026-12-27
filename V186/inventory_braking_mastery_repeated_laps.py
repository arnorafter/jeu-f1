from __future__ import annotations
import json, time
from pathlib import Path
import requests

BASE = "https://api.openf1.org/v1"
SESSIONS = {"Bahrain": 9468, "Silverstone": 9554, "Spa": 9570}

def get_laps(session_key):
    for attempt in range(7):
        r = requests.get(BASE + "/laps", params={"session_key": session_key}, timeout=180)
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(max(2 * (attempt + 1), float(r.headers.get("Retry-After", 0) or 0)))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"OpenF1 retries exhausted for session {session_key}")

def main():
    out = Path("V186/braking_mastery_repeated_laps")
    out.mkdir(parents=True, exist_ok=True)
    report = {"sessions": {}, "decision": "metadata discovery only; no mastery score or time coefficient"}
    for circuit, session_key in SESSIONS.items():
        laps = get_laps(session_key)
        drivers = {}
        for lap in laps:
            driver = str(lap.get("driver_number"))
            drivers.setdefault(driver, []).append(lap)
        summary = {}
        for driver, rows in drivers.items():
            valid = [x for x in rows if x.get("lap_duration") and x.get("date_start") and not x.get("is_pit_out_lap")]
            summary[driver] = {
                "total_laps": len(rows),
                "timed_non_pit_out_laps": len(valid),
                "lap_numbers": [x.get("lap_number") for x in valid],
                "lap_durations_s": [x.get("lap_duration") for x in valid],
            }
        report["sessions"][circuit] = {
            "session_key": session_key,
            "total_lap_records": len(laps),
            "drivers": summary,
        }
        print(circuit, "records", len(laps), "drivers", len(drivers), flush=True)
    (out / "repeated_lap_inventory.json").write_text(json.dumps(report, indent=2))
    print("INVENTORY COMPLETE", flush=True)

if __name__ == "__main__":
    main()
