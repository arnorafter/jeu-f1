#!/usr/bin/env python3
"""Collect raw FastF1 qualifying streams for Hockenheim 2019 and Nürburgring 2020.

No merged telemetry is generated: car_data and position data remain separate.
Lap-edge interpolation is explicitly disabled.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys
import pandas as pd

SESSIONS = [
    {"circuit": "Hockenheim", "year": 2019, "event_name": "German Grand Prix"},
    {"circuit": "Nürburgring", "year": 2020, "event_name": "Eifel Grand Prix"},
]

def seconds(value):
    if pd.isna(value):
        return None
    if hasattr(value, "total_seconds"):
        return float(value.total_seconds())
    return float(value)

def select_reference_laps(laps, limit=6):
    """Select the fastest accurate, timed, non-pit laps; never synthesize laps."""
    frame = laps.copy()
    if "LapTime" not in frame.columns:
        raise ValueError("FastF1 laps schema has no LapTime")
    frame = frame[frame["LapTime"].notna()]
    if "IsAccurate" in frame.columns:
        frame = frame[frame["IsAccurate"].fillna(False)]
    if "Deleted" in frame.columns:
        frame = frame[~frame["Deleted"].fillna(True)]
    for col in ("PitInTime", "PitOutTime"):
        if col in frame.columns:
            frame = frame[frame[col].isna()]
    return frame.sort_values("LapTime", kind="stable").head(limit)

def frame_seconds(series):
    if series is None or len(series) == 0:
        return []
    return [seconds(x) for x in series.dropna()]

def export_one_session(spec, output_dir, fastf1):
    out = output_dir / spec["circuit"].lower().replace(" ", "_")
    out.mkdir(parents=True, exist_ok=True)
    result = {
        **spec, "status": "FAILED", "selected_laps": [],
        "errors": [], "raw_stream_policy": "separate streams; no merge; no edge interpolation"
    }
    try:
        schedule = fastf1.get_event_schedule(spec["year"], include_testing=False)
        matches = schedule[schedule["EventName"].astype(str).str.contains(spec["event_name"], case=False, regex=False)]
        if matches.empty:
            raise RuntimeError(f"Event not found in FastF1 schedule: {spec['event_name']}")
        event = matches.iloc[0]
        session = fastf1.get_session(spec["year"], int(event["RoundNumber"]), "Q")
        session.load(laps=True, telemetry=True, weather=False, messages=False)
        result["event"] = str(event["EventName"])
        result["round_number"] = int(event["RoundNumber"])
        result["session_name"] = str(getattr(session, "name", "Qualifying"))
        candidates = select_reference_laps(session.laps, limit=6)
        for _, lap in candidates.iterrows():
            driver_number = str(lap["DriverNumber"])
            lap_number = int(lap["LapNumber"])
            # These methods return the original channel streams. Do not call get_telemetry(),
            # which merges channels and may interpolate/resample them.
            lap_obj = session.laps.loc[[lap.name]]
            car = lap_obj.get_car_data(pad=0, interpolate_edges=False)
            pos = lap_obj.get_pos_data(pad=0, interpolate_edges=False)
            folder = out / f"driver_{driver_number}_lap_{lap_number}"
            folder.mkdir(parents=True, exist_ok=True)
            car_path = folder / "car_data.csv.gz"
            pos_path = folder / "location.csv.gz"
            car.to_csv(car_path, index=False, compression="gzip")
            pos.to_csv(pos_path, index=False, compression="gzip")
            car_t = frame_seconds(car["SessionTime"]) if "SessionTime" in car.columns else []
            pos_t = frame_seconds(pos["SessionTime"]) if "SessionTime" in pos.columns else []
            lap_time_s = seconds(lap["LapTime"])
            common_s = max(0.0, min(car_t[-1], pos_t[-1]) - max(car_t[0], pos_t[0])) if car_t and pos_t else 0.0
            coverage = 100.0 * common_s / lap_time_s if lap_time_s else 0.0
            result["selected_laps"].append({
                "driver_number": driver_number,
                "driver": str(lap.get("Driver", "")),
                "lap_number": lap_number,
                "lap_time_s": lap_time_s,
                "car_data_samples": int(len(car)),
                "location_samples": int(len(pos)),
                "common_time_coverage_pct": round(coverage, 3),
                "car_data_file": str(car_path.relative_to(output_dir)),
                "location_file": str(pos_path.relative_to(output_dir)),
                "car_data_time_range_s": [car_t[0], car_t[-1]] if car_t else None,
                "location_time_range_s": [pos_t[0], pos_t[-1]] if pos_t else None,
                "edge_interpolation": False,
            })
        result["status"] = "COLLECTED" if len(result["selected_laps"]) == 6 else "INSUFFICIENT_VALID_LAPS"
        if result["status"] != "COLLECTED":
            result["errors"].append(f"Expected 6 valid laps, found {len(result['selected_laps'])}")
    except Exception as exc:
        result["errors"].append(f"{type(exc).__name__}: {exc}")
    (out / "session_manifest.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="artifacts/v184_historical")
    args = parser.parse_args()
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    try:
        import fastf1
    except Exception as exc:
        raise SystemExit(f"FastF1 import failed: {exc}")
    cache_dir = output_dir / "fastf1_cache"\n    cache_dir.mkdir(parents=True, exist_ok=True)\n    fastf1.Cache.enable_cache(str(cache_dir))
    results = [export_one_session(spec, output_dir, fastf1) for spec in SESSIONS]
    summary = {
        "version": "V184",
        "sessions": results,
        "collected_sessions": sum(x["status"] == "COLLECTED" for x in results),
        "required_sessions": len(SESSIONS),
        "all_sessions_complete": all(x["status"] == "COLLECTED" for x in results),
        "game_driver_scores_used": False,
        "pilot_seconds_calculated": False,
        "coefficients_modified": False,
        "qualification_characteristic_started": False,
    }
    (output_dir / "collection_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if summary["all_sessions_complete"] else 1

if __name__ == "__main__":
    sys.exit(main())
