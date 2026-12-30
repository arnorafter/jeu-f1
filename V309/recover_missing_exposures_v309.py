"""V309: recover five missing 2024 qualifying telemetry exposures using V174's method."""
from __future__ import annotations
import gzip, io, json, zipfile
from pathlib import Path
from typing import Any
import pandas as pd
from V174.f1_six_feature_telemetry_exposure_v174 import process_circuit, read_gz_csv_from_zip

VERSION = "V309"
TELEMETRY_SHA256 = "75838d7300ce70f2d9df8c7f91f81635db43925b489dc131535e4e2acfff94de"
WEATHER_SHA256 = "cf65f98ae2b3612ab066eace5baac57573531b94406449a5737bcf3a2f9a5d10"
TARGETS = {
    "Mexico": {"folder": "mexico", "weather_folder": "mexico", "reference_length_m": 4304, "expected_circuit": "Mexico City"},
    "Brazil": {"folder": "brazil", "weather_folder": "brazil", "reference_length_m": 4309, "expected_circuit": "Interlagos"},
    "Australia": {"folder": "australia", "weather_folder": "australia", "reference_length_m": 5278, "expected_circuit": "Melbourne"},
    "Zandvoort": {"folder": "zandvoort", "weather_folder": "netherlands", "reference_length_m": 4259, "expected_circuit": "Zandvoort"},
    "Chine": {"folder": "china", "weather_folder": "china", "reference_length_m": 5451, "expected_circuit": "Shanghai"},
}

# V174 owns the event definitions. Add only the five official reference lengths
# needed by its unchanged process_circuit() function; no existing value changes.

def _select_weather_eligible_laps(laps: pd.DataFrame, weather: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    work = laps.copy()
    work["ts"] = pd.to_datetime(work["date_start"], utc=True, format="mixed", errors="coerce")
    work["driver_number"] = pd.to_numeric(work["driver_number"], errors="coerce")
    if "is_pit_out_lap" in work:
        work["is_pit_out_lap"] = pd.to_numeric(work["is_pit_out_lap"], errors="coerce").fillna(1).astype(int).eq(1)
    for col in ("duration_sector_1", "duration_sector_2", "duration_sector_3", "lap_duration"):
        work[col] = pd.to_numeric(work[col], errors="coerce")
    work = work.dropna(subset=["ts", "driver_number", "lap_duration", "duration_sector_1", "duration_sector_2", "duration_sector_3"])
    if "is_pit_out_lap" in work:
        work = work[~work.is_pit_out_lap]
    work = work[(work.lap_duration >= 55) & (work.lap_duration <= 160)]
    eligible_count = int(len(work))
    weather = weather.copy()
    weather["ts"] = pd.to_datetime(weather["date"], utc=True, format="mixed", errors="coerce")
    weather["rainfall"] = pd.to_numeric(weather["rainfall"], errors="coerce").fillna(1).astype(int)
    weather = weather.dropna(subset=["ts"]).sort_values("ts").reset_index(drop=True)
    weather_ns = weather.ts.astype("int64").to_numpy()
    dry_indices, wet, unmatched = [], 0, 0
    for index, lap in work.iterrows():
        midpoint = lap.ts + pd.Timedelta(seconds=float(lap.lap_duration) / 2)
        pos = int(__import__("numpy").searchsorted(weather_ns, midpoint.value))
        candidates = [p for p in (pos - 1, pos) if 0 <= p < len(weather)]
        if not candidates:
            unmatched += 1
            continue
        nearest = min(candidates, key=lambda p: abs((weather.iloc[p].ts - midpoint).total_seconds()))
        if abs((weather.iloc[nearest].ts - midpoint).total_seconds()) > 90:
            unmatched += 1
            continue
        if int(weather.iloc[nearest].rainfall) > 0:
            wet += 1
            continue
        dry_indices.append(index)
    dry_laps = work.loc[dry_indices].sort_values("lap_duration").groupby("driver_number", group_keys=False).head(2).copy()
    stats = {
        "sector_complete_non_pit_laps_before_weather": eligible_count,
        "dry_laps_weather_matched": len(dry_indices),
        "wet_laps_excluded": wet,
        "weather_unmatched_laps_excluded": unmatched,
        "drivers_with_dry_laps": int(work.loc[dry_indices].driver_number.nunique()) if dry_indices else 0,
        "dry_laps_available_after_two_per_driver_cap": int(len(dry_laps)),
        "weather_sample_count": int(len(weather)),
    }
    return dry_laps, stats


def _stream_quality(timestamps: pd.Series) -> dict[str, float | int | bool]:
    values = pd.to_datetime(timestamps, utc=True, format="mixed", errors="coerce").dropna().astype("int64").to_numpy() / 1e9
    if len(values) < 2:
        return {"samples": int(len(values)), "coverage_pct": 0.0, "max_gap_s": 0.0, "valid": False}
    gaps = __import__("numpy").diff(__import__("numpy").sort(values))
    span = float(gaps.sum())
    coverage = 100.0 * float(gaps[gaps <= 0.75].sum()) / span if span else 0.0
    return {"samples": int(len(values)), "coverage_pct": round(coverage, 3), "max_gap_s": round(float(gaps.max()), 3),
            "valid": bool(len(values) >= 200 and coverage >= 94.0)}


def _selected_lap_quality(car: pd.DataFrame, gps: pd.DataFrame, selected_laps: pd.DataFrame) -> dict[str, Any]:
    car = car.copy(); gps = gps.copy()
    car["ts"] = pd.to_datetime(car["date"], utc=True, format="mixed", errors="coerce")
    gps["ts"] = pd.to_datetime(gps["date"], utc=True, format="mixed", errors="coerce")
    car["driver_number"] = pd.to_numeric(car["driver_number"], errors="coerce")
    gps["driver_number"] = pd.to_numeric(gps["driver_number"], errors="coerce")
    checks = []
    for _, lap in selected_laps.iterrows():
        start = lap.ts; end = start + pd.Timedelta(seconds=float(lap.lap_duration)); driver = lap.driver_number
        car_rows = car[(car.driver_number == driver) & (car.ts >= start) & (car.ts <= end)]
        gps_rows = gps[(gps.driver_number == driver) & (gps.ts >= start) & (gps.ts <= end)]
        checks.append({"car_data": _stream_quality(car_rows.date), "location": _stream_quality(gps_rows.date)})
    return {
        "method": "V181: at least 200 samples per stream and at least 94% of timestamp span covered by gaps <=0.75s; no interpolation",
        "selected_laps_checked": len(checks),
        "valid_laps": sum(bool(x["car_data"]["valid"] and x["location"]["valid"]) for x in checks),
        "min_car_data_samples": min((x["car_data"]["samples"] for x in checks), default=0),
        "min_location_samples": min((x["location"]["samples"] for x in checks), default=0),
        "min_car_data_coverage_pct": min((x["car_data"]["coverage_pct"] for x in checks), default=0.0),
        "min_location_coverage_pct": min((x["location"]["coverage_pct"] for x in checks), default=0.0),
    }

def recover_missing_exposures_v309(telemetry_zip: str | Path, weather_zip: str | Path) -> dict[str, Any]:
    import numpy as np
    from V174.f1_six_feature_telemetry_exposure_v174 import REFERENCE_LENGTH
    for gp, meta in TARGETS.items():
        REFERENCE_LENGTH[gp] = meta["reference_length_m"]
    results = []
    with zipfile.ZipFile(telemetry_zip) as telemetry, zipfile.ZipFile(weather_zip) as weather_archive:
        for gp, meta in TARGETS.items():
            base = f"TELEMETRIE_F1_RESULTATS/qualifications_2024/{meta['folder']}/"
            session = json.loads(telemetry.read(base + "session.json"))
            if session.get("session_name") != "Qualifying" or int(session.get("year", 0)) != 2024:
                raise ValueError(f"{gp}: source session is not 2024 qualifying")
            if session.get("circuit_short_name") != meta["expected_circuit"]:
                raise ValueError(f"{gp}: unexpected OpenF1 circuit {session.get('circuit_short_name')!r}")
            session_key = int(session["session_key"])
            car = read_gz_csv_from_zip(telemetry, base + "car_data.csv.gz")
            gps = read_gz_csv_from_zip(telemetry, base + "location.csv.gz")
            laps = read_gz_csv_from_zip(telemetry, base + "laps.csv.gz")
            for label, frame in (("car_data", car), ("location", gps), ("laps", laps)):
                keys = set(pd.to_numeric(frame["session_key"], errors="coerce").dropna().astype(int).unique())
                if keys != {session_key}:
                    raise ValueError(f"{gp}: {label} session keys {keys} do not equal {session_key}")
            weather_path = f"DONNEES_F1_COMPLETES/2024/{meta['weather_folder']}/qualifying/weather.csv.gz"
            if weather_path not in weather_archive.namelist():
                raise ValueError(f"{gp}: timestamped weather source is missing")
            weather = read_gz_csv_from_zip(weather_archive, weather_path)
            weather_keys = set(pd.to_numeric(weather["session_key"], errors="coerce").dropna().astype(int).unique())
            if weather_keys != {session_key}:
                raise ValueError(f"{gp}: weather session keys {weather_keys} do not equal {session_key}")
            selected_laps, weather_audit = _select_weather_eligible_laps(laps, weather)
            if weather_audit["weather_unmatched_laps_excluded"]:
                raise ValueError(f"{gp}: weather cannot classify all candidate laps")
            quality_gate = _selected_lap_quality(car, gps, selected_laps)
            if quality_gate["valid_laps"] != quality_gate["selected_laps_checked"]:
                raise ValueError(f"{gp}: one or more selected laps fail the V181 raw-quality gate")
            result = process_circuit(
                gp, car, gps, laps,
                "TELEMETRIE_F1_RESULTATS.zip / dedicated OpenF1 2024 qualifying",
                weather,
            )
            if result.get("status") != "diagnostic_extraction":
                raise ValueError(f"{gp}: no usable dry telemetry laps: {result}")
            if result["laps"] != weather_audit["dry_laps_available_after_two_per_driver_cap"]:
                raise ValueError(f"{gp}: selected-lap count does not reconcile with weather audit")
            if result["median_coverage_pct"] < 65:
                raise ValueError(f"{gp}: median telemetry coverage below V174's 65% gate")
            result["official_gp"] = gp
            result["source_session"] = {
                "session_key": session_key,
                "session_name": session["session_name"],
                "date_start": session["date_start"],
                "circuit_short_name": session["circuit_short_name"],
                "drivers_in_session": int(car.driver_number.nunique()),
                "raw_lap_rows": int(len(laps)),
                "car_data_rows": int(len(car)),
                "location_rows": int(len(gps)),
            }
            result["weather_audit"] = weather_audit
            result["quality_gate_v181"] = quality_gate
            result["source_session"]["weather_session_key"] = int(weather.session_key.iloc[0])
            result["weather_interpretation"] = (
                "Dry laps only; wet laps excluded using nearest timestamped weather sample."
                if weather_audit["wet_laps_excluded"] else
                "No wet lap midpoint detected in the selected qualifying sample; timestamped weather matched."
            )
            results.append(result)
    return {
        "version": VERSION,
        "method": {
            "source_implementation": "V174.process_circuit / classify_feature_masks, unchanged",
            "lap_selection": "two fastest sector-complete non-pit-out laps per driver after timestamped weather filter",
            "gps_car_alignment_tolerance_ms": 350,
            "speed_smoothing": "centered five-sample rolling median; acceleration from numpy.gradient on actual timestamps",
            "valid_sample_interval_s": [0.15, 0.40],
            "feature_masks_exclusive": True,
            "minimum_valid_distance_vs_reference_pct": 65,
            "aggregation": "mean by driver across selected laps, then median across drivers",
            "raw_quality_gate": "V181: >=200 samples per stream and >=94% of timestamp span covered by gaps <=0.75s; no interpolation",
        },
        "sources": {
            "telemetry_archive": "TELEMETRIE_F1_RESULTATS.zip",
            "telemetry_sha256": TELEMETRY_SHA256,
            "weather_archive": "DONNEES_F1_COMPLETES_RESULTATS.zip",
            "weather_sha256": WEATHER_SHA256,
        },
        "circuit_count": len(results),
        "circuits": results,
        "unresolved_official_gps": ["Allemagne — Hockenheim", "Allemagne — Nürburgring"],
        "production_coefficients_changed": False,
        "pilot_seconds_calculated": False,
        "game_driver_scores_used": False,
    }


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--telemetry-zip", required=True)
    parser.add_argument("--weather-zip", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    result = recover_missing_exposures_v309(args.telemetry_zip, args.weather_zip)
    Path(args.output).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"version": result["version"], "circuit_count": result["circuit_count"], "circuits": [{"gp": c["official_gp"], "laps": c["laps"], "drivers": c["drivers"], "coverage_pct": round(c["median_coverage_pct"], 2), "wet_excluded": c["wet_laps_excluded"]} for c in result["circuits"]]}, ensure_ascii=False))

if __name__ == "__main__":
    main()
