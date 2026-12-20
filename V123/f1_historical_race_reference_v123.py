"""V123 — transform the real 2024 OpenF1 archive into per-GP empirical references.

The output is descriptive telemetry only. It never writes game coefficients,
strategy decisions, lap counts, pit-loss inputs or weather into a race plan.
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import unicodedata
import zipfile
from pathlib import Path
from typing import Any

GAME_GP_TO_MEETING = {
    "Abu Dhabi": ("Abu Dhabi Grand Prix",),
    "Mexico": ("Mexico City Grand Prix",),
    "Canada": ("Canadian Grand Prix",),
    "Brazil": ("São Paulo Grand Prix", "Sao Paulo Grand Prix"),
    "Australia": ("Australian Grand Prix",),
    "Silverstone": ("British Grand Prix",),
    "Monza": ("Italian Grand Prix",),
    "Imola": ("Emilia Romagna Grand Prix",),
    "Espagne": ("Spanish Grand Prix",),
    "Autriche": ("Austrian Grand Prix",),
    "Hockenheim": (),
    "Nürburgring": (),
    "Zandvoort": ("Dutch Grand Prix",),
    "Japon": ("Japanese Grand Prix",),
    "Belgique": ("Belgian Grand Prix",),
    "Bahreïn": ("Bahrain Grand Prix",),
    "États-Unis": ("United States Grand Prix",),
    "Chine": ("Chinese Grand Prix",),
}
ENDPOINTS = ("drivers", "laps", "stints", "pit", "weather", "race_control", "intervals", "position")

def _norm(value: Any) -> str:
    plain = unicodedata.normalize("NFKD", str(value or "").casefold()).encode("ascii", "ignore").decode("ascii")
    return " ".join(plain.split())

def _number(row: dict[str, Any], key: str) -> float | None:
    value = row.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    value = float(value)
    return value if math.isfinite(value) else None

def _median(values: list[float]) -> float | None:
    return round(statistics.median(values), 4) if values else None

def _percentile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * q
    low = math.floor(position)
    high = math.ceil(position)
    if low == high:
        return round(ordered[low], 4)
    return round(ordered[low] + (ordered[high] - ordered[low]) * (position - low), 4)

def _read_rows(archive: zipfile.ZipFile, session_key: Any, endpoint: str) -> list[dict[str, Any]]:
    name = f"data/{session_key}/{endpoint}.json"
    try:
        payload = json.loads(archive.read(name))
    except KeyError:
        return []
    if not isinstance(payload, list):
        raise ValueError(f"Malformed OpenF1 archive member: {name}")
    return [row for row in payload if isinstance(row, dict)]

def _session_profile(archive: zipfile.ZipFile, item: dict[str, Any]) -> dict[str, Any]:
    session = item.get("session", {})
    meeting = item.get("meeting", {})
    key = session.get("session_key")
    laps = _read_rows(archive, key, "laps")
    valid_laps = []
    for row in laps:
        duration = _number(row, "lap_duration")
        if duration is None or not 40 <= duration <= 200:
            continue
        if row.get("is_pit_out_lap") is True:
            continue
        valid_laps.append((row, duration))
    lap_values = [value for _, value in valid_laps]

    stints = _read_rows(archive, key, "stints")
    compound_laps: dict[str, list[int]] = {}
    stint_lengths = []
    for row in stints:
        compound = str(row.get("compound") or "UNKNOWN").upper()
        start, end = _number(row, "lap_start"), _number(row, "lap_end")
        if start is not None and end is not None and end >= start:
            length = int(end - start + 1)
            stint_lengths.append(length)
            compound_laps.setdefault(compound, []).append(length)

    pits = _read_rows(archive, key, "pit")
    pit_metrics = {}
    for field in ("pit_duration", "lane_duration", "stop_duration"):
        values = [v for row in pits if (v := _number(row, field)) is not None and v > 0]
        if values:
            pit_metrics[field + "_median_s"] = _median(values)
            pit_metrics[field + "_observations"] = len(values)

    weather = _read_rows(archive, key, "weather")
    weather_metrics = {}
    for field in ("air_temperature", "track_temperature", "humidity", "pressure", "rainfall", "wind_speed"):
        values = [v for row in weather if (v := _number(row, field)) is not None]
        if values:
            weather_metrics[field + "_median"] = _median(values)

    control = _read_rows(archive, key, "race_control")
    safety_car_messages = []
    virtual_safety_car_messages = []
    for row in control:
        message = str(row.get("message") or "")
        upper = message.upper()
        if "VIRTUAL SAFETY CAR" in upper or "VSC" in upper:
            virtual_safety_car_messages.append(message)
        elif "SAFETY CAR" in upper:
            safety_car_messages.append(message)

    driver_rows = _read_rows(archive, key, "drivers")
    driver_numbers = sorted({str(row.get("driver_number")) for row in driver_rows if row.get("driver_number") is not None})
    lap_numbers = [int(value) for row in laps if (value := _number(row, "lap_number")) is not None and value >= 1]
    return {
        "session_key": str(key),
        "date_start": session.get("date_start"),
        "meeting_name": meeting.get("meeting_name"),
        "session_name": session.get("session_name"),
        "driver_count": len(driver_numbers),
        "valid_lap_observations": len(valid_laps),
        "median_lap_s": _median(lap_values),
        "p10_lap_s": _percentile(lap_values, 0.10),
        "p90_lap_s": _percentile(lap_values, 0.90),
        "fastest_valid_lap_s": round(min(lap_values), 4) if lap_values else None,
        "observed_max_lap_number": max(lap_numbers) if lap_numbers else None,
        "stint_count": len(stints),
        "median_stint_laps": _median([float(x) for x in stint_lengths]),
        "stint_compounds": {
            compound: {
                "stint_count": len(lengths),
                "median_stint_laps": _median([float(x) for x in lengths]),
            }
            for compound, lengths in sorted(compound_laps.items())
        },
        "pit_stop_observations": len(pits),
        "pit_metrics": pit_metrics,
        "weather_observations": len(weather),
        "weather_medians": weather_metrics,
        "safety_car_message_count": len(safety_car_messages),
        "safety_car_message_examples": safety_car_messages[:5],
        "virtual_safety_car_message_count": len(virtual_safety_car_messages),
        "raw_rows_by_endpoint": {
            endpoint: len(_read_rows(archive, key, endpoint))
            for endpoint in ENDPOINTS
        },
    }

def build_race_reference_v123(archive_path: str | Path) -> dict[str, Any]:
    with zipfile.ZipFile(archive_path) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        sessions = manifest.get("sessions", [])
        race_sessions = [
            item for item in sessions
            if str(item.get("session", {}).get("session_name", "")).casefold() == "race"
        ]
        meeting_names = sorted({
            str(item.get("meeting", {}).get("meeting_name") or "")
            for item in race_sessions
        })
        gp_profiles = []
        for gp, aliases in GAME_GP_TO_MEETING.items():
            selected = [
                item for item in race_sessions
                if _norm(item.get("meeting", {}).get("meeting_name")) in {_norm(alias) for alias in aliases}
            ]
            profiles = [_session_profile(archive, item) for item in selected]
            if profiles:
                valid = [p for p in profiles if p["median_lap_s"] is not None]
                all_lap_medians = [p["median_lap_s"] for p in valid]
                stint_counts = sum(p["stint_count"] for p in profiles)
                pit_counts = sum(p["pit_stop_observations"] for p in profiles)
                gp_profiles.append({
                    "gp": gp,
                    "status": "historical_reference_available",
                    "source_year": manifest.get("year"),
                    "source_meetings": sorted({p["meeting_name"] for p in profiles}),
                    "race_session_count": len(profiles),
                    "source_session_keys": [p["session_key"] for p in profiles],
                    "valid_lap_observations": sum(p["valid_lap_observations"] for p in profiles),
                    "median_lap_s": _median([float(x) for x in all_lap_medians]),
                    "p10_session_median_lap_s": _percentile([float(x) for x in all_lap_medians], 0.10),
                    "p90_session_median_lap_s": _percentile([float(x) for x in all_lap_medians], 0.90),
                    "fastest_valid_lap_s": min((p["fastest_valid_lap_s"] for p in profiles if p["fastest_valid_lap_s"] is not None), default=None),
                    "observed_race_laps_median": _median([float(p["observed_max_lap_number"]) for p in profiles if p["observed_max_lap_number"] is not None]),
                    "driver_counts": [p["driver_count"] for p in profiles],
                    "stint_count": stint_counts,
                    "median_stint_laps": _median([float(p["median_stint_laps"]) for p in profiles if p["median_stint_laps"] is not None]),
                    "pit_stop_observations": pit_counts,
                    "pit_metrics_by_session": {p["session_key"]: p["pit_metrics"] for p in profiles},
                    "weather_by_session": {p["session_key"]: p["weather_medians"] for p in profiles},
                    "stints_by_session": {p["session_key"]: p["stint_compounds"] for p in profiles},
                    "safety_car_messages_by_session": {p["session_key"]: p["safety_car_message_count"] for p in profiles},
                    "sessions": profiles,
                })
            else:
                gp_profiles.append({
                    "gp": gp,
                    "status": "no_2024_historical_reference",
                    "source_year": manifest.get("year"),
                    "source_meetings": [],
                    "race_session_count": 0,
                    "sessions": [],
                    "note": "No matching 2024 Grand Prix race session; retain the existing simplified circuit profile.",
                })
        return {
            "schema": "jeu-f1-historical-race-reference-v123",
            "source": "OpenF1 public API",
            "source_year": manifest.get("year"),
            "source_archive": str(archive_path),
            "source_archive_schema": manifest.get("schema"),
            "source_errors": manifest.get("errors", []),
            "session_filter": "session_name == Race; sprint sessions excluded",
            "race_session_count": len(race_sessions),
            "game_gp_count": len(gp_profiles),
            "matched_gp_count": sum(p["status"] == "historical_reference_available" for p in gp_profiles),
            "unmatched_gps": [p["gp"] for p in gp_profiles if p["status"] != "historical_reference_available"],
            "source_meetings": meeting_names,
            "usage_policy": {
                "mode": "historical_reference_only",
                "may_inform": ["player-facing historical comparisons", "engineer briefing context", "strategy context"],
                "must_not_override": [
                    "validated game coefficients or rules", "race distance", "base lap times",
                    "fuel loads", "tyre degradation", "pit lane loss", "Safety Car probability",
                    "weather inputs", "driver ratings", "car ratings", "setup optimums",
                ],
                "missing_circuits": "Keep the approved simplified geometry profiles; do not fabricate historical telemetry.",
            },
            "grand_prix": gp_profiles,
        }

def load_race_reference_v123(path: str | Path | None = None) -> dict[str, Any]:
    source = Path(path) if path else Path(__file__).resolve().parents[1] / "data" / "openf1-race-2024-reference.json"
    if not source.is_file():
        return {"schema": "jeu-f1-historical-race-reference-v123", "grand_prix": []}
    return json.loads(source.read_text(encoding="utf-8"))

def get_gp_reference_v123(gp: str, path: str | Path | None = None) -> dict[str, Any] | None:
    report = load_race_reference_v123(path)
    return next((item for item in report.get("grand_prix", []) if item.get("gp") == gp), None)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", default="data/openf1-race-2024.zip")
    parser.add_argument("--output", default="data/openf1-race-2024-reference.json")
    args = parser.parse_args()
    report = build_race_reference_v123(args.archive)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "race_sessions_only": report["race_session_count"],
        "game_gp_count": report["game_gp_count"],
        "matched_gp_count": report["matched_gp_count"],
        "unmatched_gps": report["unmatched_gps"],
        "source_errors": len(report["source_errors"]),
        "output": args.output,
    }, ensure_ascii=False, indent=2))
    return 2 if report["source_errors"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
