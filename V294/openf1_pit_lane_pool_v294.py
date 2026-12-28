"""V294 — pooled OpenF1 pit-lane transit by circuit.

The simulator models tyre-change duration separately in V91. This source
therefore estimates only pit-lane transit: lane_duration - stop_duration.
It pools eligible observations across available race seasons for the venue.
"""
from __future__ import annotations

import json
import math
import statistics
from typing import Any, Callable
from urllib.request import Request, urlopen

from V292.openf1_race_session_resolver_v292 import resolve_openf1_race_session_v292


DEFAULT_YEARS = (2024, 2025, 2026)
MIN_LANE_DURATION_S = 15.0
MAX_LANE_DURATION_S = 45.0
MAX_STOP_DURATION_S = 10.0


def _fetch_json(url: str, timeout_s: float = 12.0) -> Any:
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "jeu-f1-pit-pool-v294"})
    with urlopen(request, timeout=timeout_s) as response:
        if response.status != 200:
            raise RuntimeError(f"OpenF1 pooled pit request failed with HTTP {response.status}")
        return json.loads(response.read().decode("utf-8"))


def _finite_number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    value = float(value)
    return value if math.isfinite(value) else None


def fetch_openf1_pit_lane_transit_pool_v294(
    gp: str,
    *,
    years: tuple[int, ...] = DEFAULT_YEARS,
    fetch_json: Callable[[str], Any] | None = None,
) -> dict[str, Any]:
    """Pool normal Race pit observations across available years for one GP."""
    if not isinstance(gp, str) or not gp.strip():
        raise ValueError("V294 requires an official GP name")
    if not isinstance(years, tuple) or not years or any(type(year) is not int or year < 2023 for year in years):
        raise ValueError("V294 years must be a non-empty tuple of integer years from 2023 onward")
    if len(set(years)) != len(years):
        raise ValueError("V294 years must not contain duplicates")
    request_json = fetch_json or _fetch_json
    transit: list[float] = []
    race_sessions: list[dict[str, Any]] = []
    skipped_years: list[dict[str, Any]] = []
    for year in years:
        try:
            session = resolve_openf1_race_session_v292(
                gp, reference_year=year, fetch_json=request_json
            )
        except (ValueError, RuntimeError, OSError) as error:
            skipped_years.append({"year": year, "reason": str(error)})
            continue
        pit_url = f"https://api.openf1.org/v1/pit?session_key={session['session_key']}"
        try:
            payload = request_json(pit_url)
        except (ValueError, RuntimeError, OSError) as error:
            skipped_years.append({
                "year": year,
                "session_key": session["session_key"],
                "reason": f"OpenF1 pit observations unavailable: {error}",
            })
            continue
        if not isinstance(payload, list):
            skipped_years.append({"year": year, "reason": "OpenF1 pit response was not a list"})
            continue
        accepted = 0
        for row in payload:
            if not isinstance(row, dict):
                continue
            lane = _finite_number(row.get("lane_duration"))
            stop = _finite_number(row.get("stop_duration"))
            if lane is None or stop is None:
                continue
            if not (MIN_LANE_DURATION_S <= lane <= MAX_LANE_DURATION_S):
                continue
            if not (0.0 < stop < MAX_STOP_DURATION_S and lane > stop):
                continue
            transit.append(lane - stop)
            accepted += 1
        race_sessions.append({
            "year": year,
            "meeting_key": session["meeting_key"],
            "session_key": session["session_key"],
            "sample_count": accepted,
        })
    if not transit:
        raise ValueError(f"V294 found no normal pit observations with lane_duration and stop_duration for {gp}")
    return {
        "pit_lane_loss_s": round(statistics.median(transit), 3),
        "pit_lane_source": {
            "provider": "OpenF1",
            "endpoint": "pit",
            "gp": gp,
            "years_requested": list(years),
            "race_sessions": race_sessions,
            "skipped_years": skipped_years,
            "sample_count": len(transit),
            "aggregation": "median(lane_duration - stop_duration)",
            "filter": {
                "lane_duration_s": [MIN_LANE_DURATION_S, MAX_LANE_DURATION_S],
                "stop_duration_s": [0.0, MAX_STOP_DURATION_S],
                "normal_green_flag_proxy": "duration_window_only; no claim that race-control neutralisation has been independently excluded",
            },
            "semantics": "pit_lane_transit_excluding_stationary_tyre_change_not_net_loss_vs_on_track",
        },
    }


def bind_openf1_pit_lane_pool_v294(
    payload: Any,
    *,
    pit_lane_provider: Callable[[str, tuple[int, ...]], dict[str, Any]] | None = None,
    years: tuple[int, ...] = DEFAULT_YEARS,
) -> dict[str, Any]:
    """Fill absent pit-lane values with pooled venue data only when opted in."""
    if not isinstance(payload, dict):
        raise ValueError("V294 requires a season payload object")
    result = dict(payload)
    rounds = result.get("rounds")
    if not isinstance(rounds, list):
        return result
    if result.get("openf1_auto_resolve") is not True:
        return result
    copied_rounds = []
    source_errors = []
    for original in rounds:
        if not isinstance(original, dict):
            copied_rounds.append(original)
            continue
        item = dict(original)
        if "pit_lane_loss_s" not in item and item.get("openf1_session_key") is None:
            try:
                if pit_lane_provider is not None:
                    source = pit_lane_provider(item.get("gp"), years)
                else:
                    source = fetch_openf1_pit_lane_transit_pool_v294(
                        item.get("gp"), years=years
                    )
            except (ValueError, RuntimeError, OSError) as error:
                source_errors.append({"gp": item.get("gp"), "source": "V294", "error": str(error)})
                copied_rounds.append(item)
                continue
            if not isinstance(source, dict):
                raise ValueError("V294 pit-lane provider must return an object")
            value = _finite_number(source.get("pit_lane_loss_s"))
            if value is None or value <= 0:
                raise ValueError("V294 provider returned an invalid pit_lane_loss_s")
            item["pit_lane_loss_s"] = value
            provenance = source.get("pit_lane_source")
            if provenance is not None:
                if not isinstance(provenance, dict):
                    raise ValueError("V294 pit_lane_source must be an object")
                item["pit_lane_source"] = dict(provenance)
        copied_rounds.append(item)
    result["rounds"] = copied_rounds
    result["openf1_source_errors"] = list(result.get("openf1_source_errors", [])) + source_errors
    return result


__all__ = [
    "DEFAULT_YEARS",
    "fetch_openf1_pit_lane_transit_pool_v294",
    "bind_openf1_pit_lane_pool_v294",
]
