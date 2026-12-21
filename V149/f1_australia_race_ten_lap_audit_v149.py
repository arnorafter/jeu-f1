"""V149 — audit of real Australian GP race laps for a six-driver ten-lap sample.

Research-only. Reads the committed OpenF1 archive and selects a contiguous
10-lap window within one tyre stint. No lap is duplicated or synthesized.
"""
from __future__ import annotations

import json
import zipfile
from collections import defaultdict
from pathlib import Path
from statistics import mean

ARCHIVE = Path(__file__).resolve().parent.parent / "data" / "openf1-race-2024.zip"
SESSION_KEY = "9488"
DRIVERS = (1, 55, 11, 16, 4, 81)


def _read(archive: zipfile.ZipFile, endpoint: str):
    return json.loads(archive.read(f"data/{SESSION_KEY}/{endpoint}.json"))


def build_australia_race_ten_lap_audit_v149() -> dict:
    with zipfile.ZipFile(ARCHIVE) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        session = next(x["session"] for x in manifest["sessions"]
                       if str(x["session"].get("session_key")) == SESSION_KEY)
        laps = _read(archive, "laps")
        stints = _read(archive, "stints")
        weather = _read(archive, "weather")

    stints_by_driver = defaultdict(list)
    for stint in stints:
        stints_by_driver[int(stint["driver_number"])].append(stint)

    # Dry-race gate: retain only when every weather observation is explicitly dry.
    weather_rain = [row.get("rainfall") for row in weather]
    weather_explicitly_dry = bool(weather_rain) and all(value == 0 for value in weather_rain)

    results = []
    for driver in DRIVERS:
        driver_laps = [row for row in laps if int(row.get("driver_number", -1)) == driver]
        candidates = []
        for stint in stints_by_driver.get(driver, []):
            compound = str(stint.get("compound", "UNKNOWN")).upper()
            start = int(stint.get("lap_start", 0) or 0)
            end = int(stint.get("lap_end", 0) or 0)
            # Exclude first/last stint laps to avoid pit-entry/out contamination.
            eligible = []
            for row in driver_laps:
                lap_no = int(row.get("lap_number", 0) or 0)
                duration = row.get("lap_duration")
                sectors = [row.get(f"duration_sector_{i}") for i in (1, 2, 3)]
                if not (start < lap_no < end):
                    continue
                if duration is None or any(x is None for x in sectors):
                    continue
                if row.get("is_pit_out_lap") is True:
                    continue
                if float(duration) <= 0 or any(float(x) <= 0 for x in sectors):
                    continue
                eligible.append(row)
            eligible.sort(key=lambda row: int(row["lap_number"]))
            # Find an actually consecutive ten-lap window in a single stint.
            for index in range(max(0, len(eligible) - 9)):
                window = eligible[index:index + 10]
                numbers = [int(x["lap_number"]) for x in window]
                if numbers == list(range(numbers[0], numbers[0] + 10)):
                    candidates.append((compound, window))
                    break
        if candidates:
            compound, window = candidates[0]
            results.append({
                "driver_number": driver,
                "available": True,
                "compound": compound,
                "lap_numbers": [int(x["lap_number"]) for x in window],
                "lap_times_s": [float(x["lap_duration"]) for x in window],
                "mean_lap_s": mean(float(x["lap_duration"]) for x in window),
                "mean_sector_s": {
                    f"sector_{i}": mean(float(x[f"duration_sector_{i}"]) for x in window)
                    for i in (1, 2, 3)
                },
                "consecutive_laps": True,
                "same_stint": True,
            })
        else:
            results.append({
                "driver_number": driver,
                "available": False,
                "valid_lap_count": len(driver_laps),
                "reason": "No ten consecutive clean laps with sector data inside one tyre stint.",
            })

    return {
        "version": "V149",
        "grand_prix": "Australia",
        "session_key": SESSION_KEY,
        "session_name": session.get("session_name"),
        "session_date": session.get("date_start"),
        "source": "Committed OpenF1 2024 raw archive",
        "source_lap_observation_count": len(laps),
        "source_driver_count": len({int(x["driver_number"]) for x in laps}),
        "weather_explicitly_dry_for_entire_session": weather_explicitly_dry,
        "drivers": results,
        "selection_policy": (
            "10 consecutive laps, same driver and tyre stint, valid lap plus all "
            "three sector durations; exclude first and last stint laps and pit-out laps."
        ),
        "limitations": [
            "The archive does not provide a complete per-lap safety-car flag; SC/VSC-affected laps require a separate race-control overlay.",
            "A dry weather session-level gate does not prove identical track temperature or traffic for all drivers.",
            "The result is a historical race sample, not the game's simulated ten-lap average."
        ],
    }


if __name__ == "__main__":
    print(json.dumps(build_australia_race_ten_lap_audit_v149(), ensure_ascii=False, indent=2))
