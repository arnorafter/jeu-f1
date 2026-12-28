"""V308: source-specific recovery of Hockenheim 2019 and Nürburgring 2020 telemetry."""
from __future__ import annotations
import concurrent.futures
import hashlib
import json
import math
import urllib.parse
import urllib.request
import urllib.error
import time
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from V174.f1_six_feature_telemetry_exposure_v174 import (
    FEATURE_KEYS,
    REFERENCE_LENGTH,
    _gps_curvature,
    count_events,
    fill_short_gaps,
)

VERSION = "V308"
SOURCE_REPOS = {
    "2019": {
        "repo": "TracingInsights/2019",
        "commit": "71871ce0e4c1d24489a328a568f11ce3b8d386bb",
        "event": "German Grand Prix",
        "circuit": "Hockenheim",
        "official_gp": "Hockenheim",
        "reference_length_m": 4574,
    },
    "2020": {
        "repo": "TracingInsights/2020",
        "commit": "3b0db1211fbd7dbadc87a8c680a2ac070a02224a",
        "event": "Eifel Grand Prix",
        "circuit": "Nürburgring",
        "official_gp": "Nürburgring",
        "reference_length_m": 5148,
    },
}
BASE_TIME = pd.Timestamp("2020-01-01T00:00:00Z")
MIN_SAMPLE_DT_S = 0.05
MAX_SAMPLE_DT_S = 0.40
WEATHER_TOLERANCE_S = 90.0
GPS_CAR_ALIGNMENT_TOLERANCE = "350ms"


def _url(year: str, path: str) -> str:
    cfg = SOURCE_REPOS[year]
    encoded = urllib.parse.quote(path, safe="/")
    return f"https://raw.githubusercontent.com/{cfg['repo']}/{cfg['commit']}/{encoded}"


def _fetch_json(year: str, path: str) -> tuple[dict[str, Any], dict[str, str]]:
    url = _url(year, path)
    request = urllib.request.Request(url, headers={"User-Agent": "f1-game-research-v308"})
    last_error = None
    for attempt in range(6):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                raw = response.read()
            return json.loads(raw), {"path": f"{SOURCE_REPOS[year]['repo']}/{path}", "sha256": hashlib.sha256(raw).hexdigest()}
        except urllib.error.HTTPError as error:
            last_error = error
            if error.code not in (429, 500, 502, 503, 504):
                raise
        except urllib.error.URLError as error:
            last_error = error
        if attempt < 5:
            time.sleep(min(2 ** attempt, 20))
    raise RuntimeError(f"Could not retrieve pinned source file after retries: {url}: {last_error}")


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or value is None or value == "None":
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _nearest_weather_status(midpoint_s: float, weather_times: np.ndarray, rainfall: np.ndarray) -> str:
    pos = int(np.searchsorted(weather_times, midpoint_s))
    candidates = [i for i in (pos - 1, pos) if 0 <= i < len(weather_times)]
    if not candidates:
        return "unmatched"
    nearest = min(candidates, key=lambda i: abs(float(weather_times[i]) - midpoint_s))
    if abs(float(weather_times[nearest]) - midpoint_s) > WEATHER_TOLERANCE_S:
        return "unmatched"
    return "wet" if bool(rainfall[nearest]) else "dry"


def _classify_fastf1_source(speed_kmh, throttle_pct, brake_active, rpm, curvature_1pm, acceleration_mps2, dt_s, time_s):
    """V174 event definitions with a source-specific 50ms lower sample interval."""
    speed = np.asarray(speed_kmh, dtype=float)
    throttle = np.asarray(throttle_pct, dtype=float)
    brake = np.asarray(brake_active, dtype=bool)
    rpm = np.asarray(rpm, dtype=float)
    curvature = np.asarray(curvature_1pm, dtype=float)
    acceleration = np.asarray(acceleration_mps2, dtype=float)
    dt = np.asarray(dt_s, dtype=float)
    times = np.asarray(time_s, dtype=float)
    valid = (speed > 30) & (speed <= 380) & (rpm > 0) & (dt >= MIN_SAMPLE_DT_S) & (dt <= MAX_SAMPLE_DT_S)
    strong = valid & brake & (acceleration <= -15.0)
    medium = valid & brake & (acceleration > -15.0) & (acceleration <= -4.0)
    corner = valid & (curvature >= 0.0015)
    fast = corner & (speed >= 160) & ~(strong | medium)
    slow = corner & (speed < 160) & ~(strong | medium)
    last_class = np.zeros(len(speed), dtype=np.int8)
    previous_class = 0
    previous_corner_time = -1e9
    for i, current_time in enumerate(times):
        if slow[i]:
            previous_class = 1
            previous_corner_time = current_time
        elif fast[i]:
            previous_class = 2
            previous_corner_time = current_time
        if current_time - previous_corner_time > 2.5:
            previous_class = 0
        last_class[i] = previous_class
    acceleration_phase = valid & (throttle >= 95.0) & (acceleration >= 1.0) & ~(strong | medium | fast | slow)
    ap = acceleration_phase & (last_class == 1)
    am = acceleration_phase & (last_class == 2)
    raw = {
        "strong_braking": strong,
        "medium_braking": medium,
        "fast_corner": fast,
        "slow_corner": slow,
        "accel_after_slow_corner": ap,
        "accel_after_fast_corner": am,
    }
    closed = {}
    occupied = np.zeros(len(speed), dtype=bool)
    for key in FEATURE_KEYS:
        candidate = fill_short_gaps(raw[key], dt, 0.45) & valid & ~occupied
        closed[key] = candidate
        occupied |= candidate
    if np.any(np.sum(np.vstack([closed[k] for k in FEATURE_KEYS]), axis=0) > 1):
        raise AssertionError("FastF1 feature masks overlap")
    return valid, np.maximum(0.0, speed / 3.6 * dt), closed


def _process_fastf1_laps(gp: str, car: pd.DataFrame, gps: pd.DataFrame, laps: pd.DataFrame, reference_length_m: float) -> tuple[dict[str, Any], dict[str, Any]]:
    lap_rows = []
    quality = []
    for _, lap in laps.iterrows():
        start = lap.date_start
        end = start + pd.Timedelta(seconds=float(lap.lap_duration))
        driver = int(lap.driver_number)
        car_lap = car[(car.driver_number == driver) & (car.date >= start) & (car.date <= end)].copy().sort_values("date")
        gps_lap = gps[(gps.driver_number == driver) & (gps.date >= start) & (gps.date <= end)].copy().sort_values("date")
        car_times = car_lap.date.astype("int64").to_numpy() / 1e9
        gps_times = gps_lap.date.astype("int64").to_numpy() / 1e9
        def coverage(values):
            gaps = np.diff(np.sort(values))
            span = float(gaps.sum())
            pct = 100.0 * float(gaps[gaps <= 0.75].sum()) / span if span else 0.0
            return int(len(values)), pct, float(gaps.max()) if len(gaps) else 0.0
        car_n, car_pct, car_gap = coverage(car_times)
        gps_n, gps_pct, gps_gap = coverage(gps_times)
        quality.append({"driver_number": driver, "lap_number": int(lap.lap_number), "car_samples": car_n,
                        "gps_samples": gps_n, "car_coverage_pct": car_pct, "gps_coverage_pct": gps_pct,
                        "car_max_gap_s": car_gap, "gps_max_gap_s": gps_gap})
        if car_pct < 94.0 or gps_pct < 94.0 or car_n < 200 or gps_n < 200:
            continue
        curvature = _gps_curvature(gps_lap.rename(columns={"date": "date"}))
        car_for_merge = car_lap.rename(columns={"date": "ts"}).sort_values("ts")
        curvature = curvature.sort_values("ts")
        data = pd.merge_asof(car_for_merge, curvature, on="ts", direction="nearest", tolerance=pd.Timedelta(GPS_CAR_ALIGNMENT_TOLERANCE))
        data = data.dropna(subset=["curvature", "speed", "throttle", "brake", "rpm"]).sort_values("ts")
        if len(data) < 100:
            continue
        time_s = data.ts.astype("int64").to_numpy() / 1e9
        dt = np.diff(time_s, prepend=time_s[0])
        speed = data.speed.to_numpy(dtype=float)
        smooth_speed = pd.Series(speed / 3.6).rolling(5, center=True, min_periods=1).median().to_numpy()
        acceleration = np.gradient(smooth_speed, time_s)
        valid, distance, masks = _classify_fastf1_source(
            speed, data.throttle.to_numpy(dtype=float), data.brake.to_numpy(dtype=float) > 0,
            data.rpm.to_numpy(dtype=float), data.curvature.to_numpy(dtype=float), acceleration, dt, time_s,
        )
        valid_distance = float(distance[valid].sum())
        if valid_distance < 0.65 * reference_length_m:
            continue
        row = {
            "driver_number": driver,
            "lap_number": int(lap.lap_number),
            "lap_duration_s": float(lap.lap_duration),
            "valid_distance_m": valid_distance,
            "coverage_vs_reference": valid_distance / reference_length_m,
            "sample_count": int(valid.sum()),
        }
        for key in FEATURE_KEYS:
            row[key + "_m"] = float(distance[masks[key]].sum())
            row[key + "_events"] = count_events(masks[key], dt)
        row["unclassified_valid_m"] = valid_distance - sum(row[key + "_m"] for key in FEATURE_KEYS)
        lap_rows.append(row)
    if not lap_rows:
        raise ValueError(f"{gp}: no selected laps pass telemetry and valid-distance checks")
    frame = pd.DataFrame(lap_rows)
    per_driver = frame.groupby("driver_number").mean(numeric_only=True)
    summary = {
        "official_gp": gp,
        "status": "diagnostic_extraction",
        "laps": int(len(frame)),
        "drivers": int(len(per_driver)),
        "reference_length_m": reference_length_m,
        "median_valid_distance_m": float(per_driver.valid_distance_m.median()),
        "median_coverage_pct": 100.0 * float(per_driver.coverage_vs_reference.median()),
        "sample_count_median_per_lap": float(per_driver.sample_count.median()),
        "double_count_check": "PASS",
    }
    for key in FEATURE_KEYS:
        summary[key + "_m_per_lap"] = float(per_driver[key + "_m"].median())
        summary[key + "_events_per_lap"] = float(per_driver[key + "_events"].median())
    summary["slow_corner_exit_opportunities_per_lap"] = summary["slow_corner_events_per_lap"]
    summary["unclassified_valid_m_per_lap"] = float(per_driver.unclassified_valid_m.median())
    quality_report = {
        "method": "V181 raw-stream gate: >=200 samples and >=94% of timestamp span covered by gaps <=0.75s; no extra interpolation",
        "selected_laps_checked": int(len(laps)),
        "valid_laps": sum(1 for x in quality if x["car_samples"] >= 200 and x["gps_samples"] >= 200 and x["car_coverage_pct"] >= 94 and x["gps_coverage_pct"] >= 94),
        "min_car_samples": min((x["car_samples"] for x in quality), default=0),
        "min_gps_samples": min((x["gps_samples"] for x in quality), default=0),
        "min_car_coverage_pct": min((x["car_coverage_pct"] for x in quality), default=0.0),
        "min_gps_coverage_pct": min((x["gps_coverage_pct"] for x in quality), default=0.0),
        "lap_checks": quality,
    }
    return summary, quality_report


def _recover_one(year: str) -> tuple[dict[str, Any], list[dict[str, str]]]:
    cfg = SOURCE_REPOS[year]
    base = f"{cfg['event']}/Qualifying"
    session, session_hash = _fetch_json(year, f"{base}/session_info.json")
    drivers_data, drivers_hash = _fetch_json(year, f"{base}/drivers.json")
    weather_data, weather_hash = _fetch_json(year, f"{base}/weather.json")
    info = session.get("session_info", {})
    meeting = info.get("Meeting", {})
    circuit = meeting.get("Circuit", {})
    if info.get("Type") != "Qualifying" or circuit.get("ShortName") != cfg["circuit"]:
        raise ValueError(f"{year}: unexpected historical session metadata")
    weather_times = np.asarray(weather_data["wT"], dtype=float)
    weather_rain = np.asarray(weather_data["wR"], dtype=bool)
    if len(weather_times) != len(weather_rain) or np.any(np.diff(weather_times) <= 0):
        raise ValueError(f"{year}: invalid weather series")
    source_hashes = [session_hash, drivers_hash, weather_hash]
    rejected_laps = []
    candidate_counts = {"dry": 0, "wet": 0, "unmatched": 0, "eligible": 0}
    driver_items = drivers_data.get("drivers", [])

    def load_driver_laps(driver: dict[str, Any]):
        code = driver["driver"]
        data, digest = _fetch_json(year, f"{base}/{code}/laptimes.json")
        return driver, data, digest

    if len(driver_items) < 18:
        raise ValueError(f"{year}: fewer than 18 qualifying telemetry drivers")
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        driver_payloads = list(pool.map(load_driver_laps, driver_items))

    telemetry_jobs = []
    for driver, lap_data, digest in driver_payloads:
        source_hashes.append(digest)
        candidates = []
        for i, lap_number in enumerate(lap_data.get("lap", [])):
            duration = _number(lap_data.get("time", [])[i])
            s1 = _number(lap_data.get("s1", [])[i])
            s2 = _number(lap_data.get("s2", [])[i])
            s3 = _number(lap_data.get("s3", [])[i])
            start_s = _number(lap_data.get("lST", [])[i])
            pit_out = lap_data.get("pout", [None])[i]
            if duration is None or not 55 <= duration <= 160 or any(x is None for x in (s1, s2, s3, start_s)):
                continue
            if pit_out not in (None, "None"):
                continue
            candidate_counts["eligible"] += 1
            status = _nearest_weather_status(start_s + duration / 2, weather_times, weather_rain)
            if status == "unmatched":
                candidate_counts["unmatched"] += 1
                continue
            if status == "wet":
                candidate_counts["wet"] += 1
                continue
            candidate_counts["dry"] += 1
            candidates.append({
                "lap_number": int(lap_number), "lap_duration_s": duration,
                "duration_sector_1": s1, "duration_sector_2": s2, "duration_sector_3": s3,
                "lap_start_session_s": start_s,
            })
        candidates.sort(key=lambda x: x["lap_duration_s"])
        # Fetch a third candidate so a lap rejected by the coordinate integrity gate
        # can be replaced by the next-fastest dry, sector-complete lap.
        for candidate in candidates[:3]:
            telemetry_jobs.append((driver, candidate))

    if candidate_counts["unmatched"]:
        raise ValueError(f"{year}: {candidate_counts['unmatched']} lap midpoints have no matching weather sample")
    if len(telemetry_jobs) < 45:
        raise ValueError(f"{year}: insufficient dry telemetry candidates")

    def load_telemetry(job):
        driver, lap = job
        code = driver["driver"]
        path = f"{base}/{code}/{lap['lap_number']}_tel.json"
        data, digest = _fetch_json(year, path)
        return driver, lap, data.get("tel", {}), digest, path

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        telemetry_payloads = list(pool.map(load_telemetry, telemetry_jobs))

    accepted_by_driver: dict[int, list[dict[str, Any]]] = {}
    for driver, lap, tel, digest, path in telemetry_payloads:
        source_hashes.append({"path": f"{cfg['repo']}/{path}", "sha256": digest["sha256"]})
        identity = f"{year}/{driver['driver']}/{lap['lap_number']}"
        required = ("time", "rpm", "speed", "throttle", "brake", "x", "y", "distance")
        if any(key not in tel for key in required):
            rejected_laps.append({"driver_code": driver["driver"], "lap_number": lap["lap_number"], "reason": "missing_telemetry_channel"})
            continue
        arrays = {key: [_number(x) for x in tel[key]] for key in required}
        lengths = {len(v) for v in arrays.values()}
        if len(lengths) != 1:
            rejected_laps.append({"driver_code": driver["driver"], "lap_number": lap["lap_number"], "reason": "channel_length_mismatch"})
            continue
        times = np.asarray(arrays["time"], dtype=float)
        if len(times) < 200 or np.any(np.diff(times) <= 0):
            rejected_laps.append({"driver_code": driver["driver"], "lap_number": lap["lap_number"], "reason": "invalid_time_vector"})
            continue
        if abs(float(times[-1]) - lap["lap_duration_s"]) > 1.0:
            rejected_laps.append({"driver_code": driver["driver"], "lap_number": lap["lap_number"], "reason": "telemetry_duration_mismatch"})
            continue
        if any(any(value is None for value in arrays[key]) for key in required):
            rejected_laps.append({"driver_code": driver["driver"], "lap_number": lap["lap_number"], "reason": "nonnumeric_telemetry_sample"})
            continue
        x = np.asarray(arrays["x"], dtype=float)
        y = np.asarray(arrays["y"], dtype=float)
        speed = np.asarray(arrays["speed"], dtype=float)
        rpm = np.asarray(arrays["rpm"], dtype=float)
        throttle = np.asarray(arrays["throttle"], dtype=float)
        brake = np.asarray(arrays["brake"], dtype=float)
        sample_gaps = np.diff(times)
        path_length_m = float(np.hypot(np.diff(x), np.diff(y)).sum() / 10.0)
        distance_channel_m = float(arrays["distance"][-1])
        coordinate_path_ratio = path_length_m / distance_channel_m if distance_channel_m > 0 else 0.0
        # A tighter 5% path-vs-distance check rejects incomplete GPS traces.
        if not 0.95 <= coordinate_path_ratio <= 1.05:
            rejected_laps.append({"driver_code": driver["driver"], "lap_number": lap["lap_number"],
                                  "reason": "coordinate_path_ratio_outside_0.95_1.05",
                                  "coordinate_path_ratio": coordinate_path_ratio})
            continue
        raw_gaps = np.diff(np.sort(times))
        raw_span = float(raw_gaps.sum())
        raw_coverage = 100.0 * float(raw_gaps[raw_gaps <= 0.75].sum()) / raw_span if raw_span else 0.0
        if len(times) < 200 or raw_coverage < 94.0:
            rejected_laps.append({"driver_code": driver["driver"], "lap_number": lap["lap_number"],
                                  "reason": "V181_raw_stream_quality_gate_failed", "coverage_pct": raw_coverage})
            continue
        driver_number = int(driver["dn"])
        start = BASE_TIME + pd.to_timedelta(lap["lap_start_session_s"], unit="s")
        dates = start + pd.to_timedelta(times, unit="s")
        candidate = {
            "lap_duration_s": lap["lap_duration_s"],
            "car_frame": pd.DataFrame({"date": dates, "driver_number": driver_number, "speed": speed,
                                        "throttle": throttle, "brake": brake, "rpm": rpm}),
            "gps_frame": pd.DataFrame({"date": dates, "driver_number": driver_number, "x": x, "y": y}),
            "lap_row": {"date_start": start, "driver_number": driver_number, "lap_number": lap["lap_number"],
                        "duration_sector_1": lap["duration_sector_1"], "duration_sector_2": lap["duration_sector_2"],
                        "duration_sector_3": lap["duration_sector_3"], "lap_duration": lap["lap_duration_s"],
                        "is_pit_out_lap": False},
            "manifest": {"driver_code": driver["driver"], "driver_number": driver_number,
                         "lap_number": lap["lap_number"], "lap_duration_s": lap["lap_duration_s"],
                         "sample_count": int(len(times)), "min_sample_interval_s": float(sample_gaps.min()),
                         "median_sample_interval_s": float(np.median(sample_gaps)),
                         "max_sample_interval_s": float(sample_gaps.max()), "xy_path_length_m": path_length_m,
                         "distance_channel_m": distance_channel_m, "coordinate_path_ratio": coordinate_path_ratio,
                         "source_file": f"{cfg['repo']}/{path}"},
        }
        accepted_by_driver.setdefault(driver_number, []).append(candidate)

    car_frames, gps_frames, lap_rows, selected_manifest = [], [], [], []
    for driver_number, accepted in accepted_by_driver.items():
        accepted.sort(key=lambda item: item["lap_duration_s"])
        for item in accepted[:2]:
            car_frames.append(item["car_frame"])
            gps_frames.append(item["gps_frame"])
            lap_rows.append(item["lap_row"])
            selected_manifest.append(item["manifest"])

    if len(selected_manifest) < 30 or len(accepted_by_driver) < 18:
        raise ValueError(f"{year}: insufficient drivers or coordinate-verified laps after fallback selection")
    car = pd.concat(car_frames, ignore_index=True).sort_values(["driver_number", "date"])
    gps = pd.concat(gps_frames, ignore_index=True).sort_values(["driver_number", "date"])
    laps = pd.DataFrame(lap_rows)
    weather = pd.DataFrame({"date": BASE_TIME + pd.to_timedelta(weather_times, unit="s"), "rainfall": weather_rain.astype(int)})
    REFERENCE_LENGTH[cfg["official_gp"]] = cfg["reference_length_m"]
    summary, quality = _process_fastf1_laps(cfg["official_gp"], car, gps, laps, cfg["reference_length_m"])
    if quality["valid_laps"] != quality["selected_laps_checked"]:
        raise ValueError(f"{year}: one or more selected laps fail V181 quality gate")
    if summary["median_coverage_pct"] < 65.0:
        raise ValueError(f"{year}: median valid distance below 65%")
    if summary["drivers"] < 18:
        raise ValueError(f"{year}: fewer than 18 drivers contribute accepted laps")
    summary["selected_laps_count"] = len(selected_manifest)
    summary["selected_driver_count"] = len(accepted_by_driver)
    summary["selected_laps_rejected_by_65pct_distance_gate"] = len(selected_manifest) - summary["laps"]
    summary["coordinate_path_rejected_laps"] = [x for x in rejected_laps if x["reason"] == "coordinate_path_ratio_outside_0.95_1.05"]
    summary["other_rejected_laps"] = [x for x in rejected_laps if x["reason"] != "coordinate_path_ratio_outside_0.95_1.05"]
    summary.update({
        "source": "TracingInsights public FastF1-derived per-lap telemetry",
        "source_repo": cfg["repo"],
        "source_commit": cfg["commit"],
        "source_session": {
            "event": cfg["event"], "session_type": info.get("Type"), "session_name": info.get("Name"),
            "date": info.get("StartDate"), "circuit_short_name": circuit.get("ShortName"),
            "driver_count": len(driver_items), "weather_samples": int(len(weather_times)),
        },
        "weather_audit": {
            "sector_complete_non_pit_laps_before_weather": candidate_counts["eligible"],
            "dry_laps_weather_matched": candidate_counts["dry"],
            "wet_laps_excluded": candidate_counts["wet"],
            "weather_unmatched_laps_excluded": candidate_counts["unmatched"],
            "selected_dry_laps": len(selected_manifest),
        },
        "quality_gate_v181": quality,
        "sampling_adapter": {
            "minimum_sample_interval_s": MIN_SAMPLE_DT_S,
            "maximum_sample_interval_s": MAX_SAMPLE_DT_S,
            "reason": "FastF1-derived merged telemetry has a denser native sample cadence than the OpenF1 V174 streams; 50ms lower bound excludes duplicate/near-duplicate samples while preserving raw timestamps.",
            "additional_interpolation": False,
            "coordinate_unit": "decimetres; selected lap X/Y path length divided by 10 must reconcile with the source Distance channel within 5%",
            "coordinate_path_ratio_gate": [0.95, 1.05],
        },
        "selected_laps": selected_manifest,
    })
    return summary, source_hashes

def recover_german_telemetry_v308() -> dict[str, Any]:
    results, source_files = [], []
    for year in ("2019", "2020"):
        result, hashes = _recover_one(year)
        results.append(result)
        source_files.extend(hashes)
    return {
        "version": VERSION,
        "method": {
            "event_definitions": "V174 six exclusive feature definitions and thresholds unchanged",
            "source_adapter": "FastF1-derived telemetry; 50ms to 400ms valid sample interval; raw timestamps retained",
            "lap_selection": "two fastest sector-complete non-pit-out laps per driver after timestamped weather filter",
            "gps_car_alignment_tolerance_ms": 350,
            "speed_smoothing": "centered five-sample rolling median; acceleration from numpy.gradient on actual timestamps",
            "feature_masks_exclusive": True,
            "minimum_valid_distance_vs_reference_pct": 65,
            "aggregation": "mean by driver across selected laps, then median across drivers",
        },
        "source_commits": {year: cfg["commit"] for year, cfg in SOURCE_REPOS.items()},
        "source_file_count": len(source_files),
        "source_files": source_files,
        "circuits": results,
        "unresolved_official_gps": [],
        "production_coefficients_changed": False,
        "pilot_seconds_calculated": False,
        "game_driver_scores_used": False,
    }


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    result = recover_german_telemetry_v308()
    Path(args.output).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"version": result["version"], "source_file_count": result["source_file_count"],
                      "circuits": [{"gp": x["official_gp"], "laps": x["laps"], "drivers": x["drivers"],
                                   "coverage_pct": round(x["median_coverage_pct"], 2),
                                   "wet_excluded": x["weather_audit"]["wet_laps_excluded"]} for x in result["circuits"]]}, ensure_ascii=False))

if __name__ == "__main__":
    main()
