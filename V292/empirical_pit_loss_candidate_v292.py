"""V292 — exploratory empirical net pit-loss estimate from matched race laps.

This is a research diagnostic, not an approved V91 calibration. For each stop,
compare the in-lap and out-lap with same-driver clean-lap baselines immediately
around the stop. Subtract the measured stationary interval where OpenF1 exposes
it. Preserve raw per-stop rows and reject incomplete/ambiguous lap pairs.
"""
from __future__ import annotations

import math
import statistics
from typing import Any

SESSIONS_URL = "https://api.openf1.org/v1/sessions"
PIT_URL = "https://api.openf1.org/v1/pit"
LAPS_URL = "https://api.openf1.org/v1/laps"
RACE_CONTROL_URL = "https://api.openf1.org/v1/race_control"
GERMAN_LOCATIONS = {"Hockenheim": "Hockenheim", "Nürburgring": "Nürburg"}
JOLPICA_ROUNDS = {"Hockenheim": 11, "Nürburgring": 11}
JOLPICA_BASE = "https://api.jolpi.ca/ergast/f1"


def _race_session_v292(requests_module: Any, gp: str, year: int) -> dict[str, Any]:
    from V290.race_weather_reference_v290 import (
        _openf1_get_json_v290, _openf1_race_session_v290, _normalise_openf1_text,
    )
    if gp not in GERMAN_LOCATIONS:
        return _openf1_race_session_v290(requests_module, gp, year)
    rows = _openf1_get_json_v290(
        requests_module, SESSIONS_URL, {"year": year, "session_name": "Race"}
    )
    wanted = _normalise_openf1_text(GERMAN_LOCATIONS[gp])
    matches = [
        row for row in rows if isinstance(row, dict)
        and _normalise_openf1_text(row.get("country_name")) == "germany"
        and _normalise_openf1_text(row.get("location")) == wanted
    ]
    if len(matches) != 1:
        raise ValueError(f"V292 expected one German Race session for {gp} {year}; found {len(matches)}")
    return matches[0]


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    value = float(value)
    return value if math.isfinite(value) and value > 0 else None


def _neutralized_laps_v292(messages: list[dict[str, Any]]) -> set[int]:
    """Conservatively mark laps around SC/VSC/red-flag race-control messages."""
    marked: set[int] = set()
    for row in messages:
        if not isinstance(row, dict) or type(row.get("lap_number")) is not int:
            continue
        category = str(row.get("category") or "").casefold()
        message = str(row.get("message") or "").casefold()
        flag = str(row.get("flag") or "").casefold()
        if category == "safetycar" or flag == "red" or any(
            token in message for token in ("safety car", "virtual safety car", "vsc", "red flag")
        ):
            lap = row["lap_number"]
            marked.update(range(max(1, lap - 2), lap + 3))
    return marked


def analyse_pit_stop_v292(
    pit: dict[str, Any], laps: list[dict[str, Any]],
    neutralized_laps: set[int] | None = None,
    *, require_outlap_flag: bool = True,
) -> dict[str, Any] | None:
    """Return one paired in/out lap excess; None means evidence is incomplete."""
    driver = pit.get("driver_number")
    pit_lap = pit.get("lap_number")
    stop = _number(pit.get("stop_duration"))
    lane = _number(pit.get("lane_duration", pit.get("pit_duration")))
    if not ((type(driver) is int) or (isinstance(driver, str) and driver.strip())) or type(pit_lap) is not int:
        return None
    neutralized_laps = neutralized_laps or set()
    if any(n in neutralized_laps for n in (pit_lap - 1, pit_lap, pit_lap + 1, pit_lap + 2)):
        return None
    if stop is not None and not 1.0 <= stop <= 8.0:
        return None
    by_lap = {
        row.get("lap_number"): row for row in laps
        if isinstance(row, dict) and row.get("driver_number") == driver
        and type(row.get("lap_number")) is int
    }
    inlap = by_lap.get(pit_lap)
    outlap = by_lap.get(pit_lap + 1)
    if not isinstance(inlap, dict) or not isinstance(outlap, dict):
        return None
    in_s, out_s = _number(inlap.get("lap_duration")), _number(outlap.get("lap_duration"))
    if in_s is None or out_s is None or (require_outlap_flag and outlap.get("is_pit_out_lap") is not True):
        return None

    pre = []
    post = []
    for n in (pit_lap - 3, pit_lap - 2, pit_lap - 1):
        row = by_lap.get(n)
        value = _number(row.get("lap_duration")) if isinstance(row, dict) else None
        if value is not None and row.get("is_pit_out_lap") is not True:
            pre.append(value)
    for n in (pit_lap + 2, pit_lap + 3, pit_lap + 4):
        row = by_lap.get(n)
        value = _number(row.get("lap_duration")) if isinstance(row, dict) else None
        if value is not None and row.get("is_pit_out_lap") is not True:
            post.append(value)
    if len(pre) < 2 or len(post) < 2:
        return None

    pre_baseline, post_baseline = statistics.median(pre), statistics.median(post)
    paired_excess = (in_s - pre_baseline) + (out_s - post_baseline)
    if in_s > pre_baseline * 1.35 or out_s > post_baseline * 1.35:
        return None
    net_candidate = paired_excess - stop if stop is not None else None
    if stop is not None and not 0.0 < net_candidate < 40.0:
        return None
    if stop is None and not 0.0 < paired_excess < 40.0:
        return None
    result = {
        "driver_number": driver,
        "pit_lap": pit_lap,
        "inlap_s": round(in_s, 3),
        "outlap_s": round(out_s, 3),
        "pre_clean_laps_s": [round(x, 3) for x in pre],
        "post_clean_laps_s": [round(x, 3) for x in post],
        "pre_baseline_s": round(pre_baseline, 3),
        "post_baseline_s": round(post_baseline, 3),
        "paired_excess_including_stationary_s": round(paired_excess, 3),
        "stop_duration_s": round(stop, 3) if stop is not None else None,
        "lane_duration_s": round(lane, 3) if lane is not None else None,
        "net_pit_loss_candidate_s": round(net_candidate, 3) if net_candidate is not None else None,
        "gross_excess_only_s": round(paired_excess, 3) if stop is None else None,
        "baseline_sample_counts": {"before": len(pre), "after": len(post)},
    }
    return result



def _parse_jolpica_time_v292(value: Any) -> float | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parts = value.strip().split(":")
        if len(parts) == 2:
            result = float(parts[0]) * 60.0 + float(parts[1])
        elif len(parts) == 1:
            result = float(parts[0])
        else:
            return None
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) and result > 0 else None



def _jolpica_request_v292(requests_module: Any, url: str, params: dict[str, Any]) -> Any:
    import time
    last_response = None
    for attempt in range(5):
        response = requests_module.get(
            url, params=params, timeout=30,
            headers={"User-Agent": "F1-simulation-research/1.0"},
        )
        if response.status_code == 429:
            last_response = response
            retry_after = response.headers.get("Retry-After")
            try:
                delay = float(retry_after) if retry_after else min(30.0, 2.0 ** (attempt + 2))
            except (TypeError, ValueError):
                delay = min(30.0, 2.0 ** (attempt + 2))
            time.sleep(max(1.0, delay))
            continue
        response.raise_for_status()
        return response
    if last_response is not None:
        last_response.raise_for_status()
    raise RuntimeError(f"V292 Jolpica request exhausted retries: {url}")


def _collect_german_jolpica_v292(requests_module: Any, gp: str, year: int) -> dict[str, Any]:
    """Collect historical lap and pit-stop records; no stationary split is published."""
    round_number = JOLPICA_ROUNDS[gp]
    root = f"{JOLPICA_BASE}/{year}/{round_number}"
    pit_url = f"{root}/pitstops.json"
    laps_url = f"{root}/laps.json"
    pit_response = _jolpica_request_v292(requests_module, pit_url, {"limit": 100})
    pit_payload = pit_response.json()
    try:
        pit_races = pit_payload["MRData"]["RaceTable"]["Races"]
        if len(pit_races) != 1:
            raise ValueError("expected exactly one Jolpica pit-stop race object")
        raw_pits = pit_races[0].get("PitStops", [])
    except (KeyError, TypeError) as exc:
        raise ValueError(f"V292 malformed Jolpica pit-stop payload for {gp} {year}") from exc

    # Jolpica paginates the nested lap timing rows, not just the outer lap objects.
    # A limit of 100 therefore returns only about five laps for a 20-car field.
    raw_laps_by_number: dict[int, dict[str, Any]] = {}
    offset, page_count, total_rows, page_limit = 0, 0, None, 100
    while total_rows is None or offset < total_rows:
        lap_response = _jolpica_request_v292(
            requests_module, laps_url, {"limit": page_limit, "offset": offset}
        )
        lap_payload = lap_response.json()
        try:
            metadata = lap_payload["MRData"]
            total_rows = int(metadata.get("total", 0))
            page_limit = int(metadata.get("limit", page_limit))
            lap_races = metadata["RaceTable"]["Races"]
            if len(lap_races) != 1:
                raise ValueError("expected exactly one Jolpica lap race object")
            page_laps = lap_races[0].get("Laps", [])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"V292 malformed Jolpica lap payload for {gp} {year}") from exc
        for lap in page_laps:
            try:
                lap_number = int(lap["number"])
            except (KeyError, TypeError, ValueError):
                continue
            target = raw_laps_by_number.setdefault(lap_number, {"number": str(lap_number), "Timings": []})
            target["Timings"].extend(lap.get("Timings", []))
        page_count += 1
        if not page_laps or page_limit <= 0 or total_rows <= offset:
            break
        offset += page_limit
        if offset < total_rows:
            import time
            time.sleep(1.05)
    raw_laps = [raw_laps_by_number[key] for key in sorted(raw_laps_by_number)]
    laps = []
    timing_count = 0
    for lap in raw_laps:
        try:
            number = int(lap["number"])
        except (KeyError, TypeError, ValueError):
            continue
        for timing in lap.get("Timings", []):
            timing_count += 1
            driver_id = timing.get("driverId")
            duration = _parse_jolpica_time_v292(timing.get("time"))
            if isinstance(driver_id, str) and duration is not None:
                laps.append({
                    "driver_number": driver_id, "lap_number": number,
                    "lap_duration": duration,
                })
    pits = []
    for pit in raw_pits:
        try:
            driver_id = pit["driverId"]
            lap_number = int(pit["lap"])
        except (KeyError, TypeError, ValueError):
            continue
        pits.append({
            "driver_number": driver_id, "lap_number": lap_number,
            "stop_duration": None,
            "lane_duration": _parse_jolpica_time_v292(pit.get("duration")),
        })
    records = []
    for pit in pits:
        item = analyse_pit_stop_v292(pit, laps, set(), require_outlap_flag=False)
        if item is not None:
            item["outlap_association"] = "lap_n_plus_1_inferred_from_pit_lap; no source outlap flag"
            records.append(item)
    gross = [r["gross_excess_only_s"] for r in records if r["gross_excess_only_s"] is not None]
    return {
        "gp": gp, "season_year": year, "session": "R",
        "pit_event_count": len(pits), "paired_event_count": len(records),
        "raw_lap_row_count": len(raw_laps), "timing_row_count": timing_count,
        "lap_pages_count": page_count,
        "first_lap_row_sample": raw_laps[0] if raw_laps else None,
        "first_pit_row_sample": raw_pits[0] if raw_pits else None,
        "neutralized_lap_count": None,
        "net_candidate_event_count": 0, "gross_only_event_count": len(gross),
        "median_net_pit_loss_candidate_s": None,
        "median_gross_excess_only_s": round(statistics.median(gross), 3) if gross else None,
        "records": records,
        "source": "Jolpica Ergast-compatible historical race lap and pit-stop endpoints",
        "source_url": pit_url,
        "lap_source_url": laps_url,
        "method": "paired inlap/outlap excess vs same-driver adjacent clean-lap medians; no stationary duration available, therefore gross-only",
        "status": "gross_only_not_net_not_approved",
        "limitations": [
            "Jolpica pit-stop duration is total pit passage, not stationary tyre-change duration",
            "outlap is inferred as lap n+1 because the historical feed has no is_pit_out_lap flag",
            "no race-control neutralization filter is available in this extraction",
            "gross excess cannot be used as V91 pit_lane_loss_s",
        ],
    }


def collect_pit_loss_candidates_v292(gp: str) -> dict[str, Any]:
    from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
    from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
    from V290.race_weather_reference_v290 import _openf1_get_json_v290
    if gp not in OFFICIAL_GPS:
        raise ValueError(f"V292 unknown GP: {gp!r}")
    year = get_official_race_distance_v272(gp)["reference_year"]
    import requests
    if gp in JOLPICA_ROUNDS:
        return _collect_german_jolpica_v292(requests, gp, year)
    session = _race_session_v292(requests, gp, year)
    session_key = session.get("session_key")
    if type(session_key) is not int:
        raise ValueError(f"V292 invalid Race session key for {gp} {year}")
    pits = _openf1_get_json_v290(requests, PIT_URL, {"session_key": session_key})
    laps = _openf1_get_json_v290(requests, LAPS_URL, {"session_key": session_key})
    race_control = _openf1_get_json_v290(requests, RACE_CONTROL_URL, {"session_key": session_key})
    if not isinstance(pits, list) or not isinstance(laps, list) or not isinstance(race_control, list):
        raise ValueError(f"V292 invalid OpenF1 pit/laps payload for {gp} {year}")
    neutralized = _neutralized_laps_v292(race_control)
    records = []
    for pit in pits:
        if isinstance(pit, dict):
            item = analyse_pit_stop_v292(pit, laps, neutralized)
            if item is not None:
                records.append(item)
    net = [r["net_pit_loss_candidate_s"] for r in records if r["net_pit_loss_candidate_s"] is not None]
    gross = [r["gross_excess_only_s"] for r in records if r["gross_excess_only_s"] is not None]
    return {
        "gp": gp, "season_year": year, "session_key": session_key,
        "pit_event_count": len(pits), "paired_event_count": len(records),
        "neutralized_lap_count": len(neutralized),
        "net_candidate_event_count": len(net), "gross_only_event_count": len(gross),
        "median_net_pit_loss_candidate_s": round(statistics.median(net), 3) if net else None,
        "median_gross_excess_only_s": round(statistics.median(gross), 3) if gross else None,
        "p25_net_candidate_s": round(statistics.quantiles(net, n=4)[0], 3) if len(net) >= 4 else None,
        "p75_net_candidate_s": round(statistics.quantiles(net, n=4)[2], 3) if len(net) >= 4 else None,
        "records": records,
        "source": "OpenF1 race pit and laps endpoints",
        "source_url": "https://openf1.org/docs/",
        "method": "paired inlap/outlap excess vs same-driver adjacent clean-lap medians; subtract measured stop_duration; reject neutralized windows, stops outside 1-8s, implausible lap multipliers and net candidates outside 0-40s",
        "status": "exploratory_not_approved_calibration",
        "limitations": [
            "pace, tyre age/compound, traffic, weather and race-control effects can bias adjacent-lap baselines",
            "pit-lap association assumes pit lap n is in-lap and n+1 is the out-lap; out-lap flag is required",
            "Hockenheim 2019 and Nürburgring 2020 have no OpenF1 stop_duration; only gross excess is reported",
            "no candidate is bound to V91 pit_lane_loss_s",
            "filters improve comparability but do not remove all traffic, compound, fuel and weather confounding",
        ],
    }


__all__ = ["analyse_pit_stop_v292", "collect_pit_loss_candidates_v292"]
