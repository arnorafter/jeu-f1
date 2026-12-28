"""V291 — OpenF1 pit-lane transit component, excluding stationary tyre change.

Uses an explicit session key or opt-in V292 resolution. V91 adds the tyre
change separately, so only lane_duration - stop_duration is accepted.
"""
from __future__ import annotations

import json
import math
import statistics
from typing import Any, Callable

from V292.openf1_race_session_resolver_v292 import resolve_openf1_race_session_v292
from urllib.request import Request, urlopen


def _fetch_json(url: str, timeout_s: float = 12.0) -> Any:
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "jeu-f1-pit-source-v291"})
    with urlopen(request, timeout=timeout_s) as response:
        if response.status != 200:
            raise RuntimeError(f"OpenF1 pit request failed with HTTP {response.status}")
        return json.loads(response.read().decode("utf-8"))


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    value = float(value)
    return value if math.isfinite(value) else None


def fetch_openf1_pit_lane_transit_v291(
    session_key: str | int | None = None,
    *,
    gp: str | None = None,
    reference_year: int | None = None,
    fetch_json: Callable[[str], Any] | None = None,
) -> dict[str, Any]:
    """Return median lane transit time, with stationary stop time removed."""
    request_json = fetch_json or _fetch_json
    if session_key is None:
        if not isinstance(gp, str) or not gp:
            raise ValueError("V291 requires a session_key or a GP for automatic session resolution")
        resolved = resolve_openf1_race_session_v292(
            gp, reference_year=reference_year, fetch_json=request_json
        )
        session_key = resolved["session_key"]
        session = {
            "session_name": resolved["session_name"],
            "meeting_key": resolved["meeting_key"],
            "date_start": resolved["date_start"],
        }
    else:
        if isinstance(session_key, bool) or not str(session_key).isdigit():
            raise ValueError("V291 requires an explicit numeric OpenF1 session_key")
        session_url = f"https://api.openf1.org/v1/sessions?session_key={session_key}"
        session_payload = request_json(session_url)
        if not isinstance(session_payload, list):
            raise ValueError("V291 OpenF1 session response must be a list")
        sessions = [row for row in session_payload if isinstance(row, dict)]
        if len(sessions) != 1 or str(sessions[0].get("session_name", "")).casefold() != "race":
            raise ValueError(f"V291 session {session_key} must identify exactly one Race session")
        session = sessions[0]

    pit_url = f"https://api.openf1.org/v1/pit?session_key={session_key}"
    payload = request_json(pit_url)
    if not isinstance(payload, list):
        raise ValueError("V291 OpenF1 pit response must be a list")
    transit = []
    observed = 0
    for row in payload:
        if not isinstance(row, dict):
            continue
        lane = _number(row.get("lane_duration"))
        stop = _number(row.get("stop_duration"))
        if lane is None or stop is None:
            continue
        observed += 1
        component = lane - stop
        if lane <= 0 or stop <= 0 or component <= 0:
            continue
        transit.append(component)
    if not transit:
        raise ValueError(
            f"V291 session {session_key} has no pit observations with both lane_duration and stop_duration"
        )
    return {
        "pit_lane_loss_s": round(statistics.median(transit), 3),
        "pit_lane_source": {
            "provider": "OpenF1",
            "endpoint": "pit",
            "session_key": str(session_key),
            "session_name": session.get("session_name"),
            "meeting_key": session.get("meeting_key"),
            "date_start": session.get("date_start"),
            "sample_count": len(transit),
            "rows_with_both_durations": observed,
            "aggregation": "median(lane_duration - stop_duration)",
            "semantics": "pit_lane_transit_excluding_stationary_tyre_change_not_net_loss_vs_on_track",
        },
    }


def bind_openf1_pit_lane_transit_v291(
    payload: Any,
    *,
    pit_lane_provider: Callable[[str | int], dict[str, Any]] | None = None,
    allow_auto_resolve: bool = True,
) -> dict[str, Any]:
    """Copy a season payload and fill only absent pit-lane transit components."""
    if not isinstance(payload, dict):
        raise ValueError("V291 requires a season payload object")
    result = dict(payload)
    rounds = result.get("rounds")
    if not isinstance(rounds, list):
        return result
    copied_rounds = []
    source_errors = []
    for original in rounds:
        if not isinstance(original, dict):
            copied_rounds.append(original)
            continue
        item = dict(original)
        if "pit_lane_loss_s" not in item and (
            item.get("openf1_session_key") is not None
            or (allow_auto_resolve and result.get("openf1_auto_resolve") is True)
        ):
            if pit_lane_provider is not None:
                source = pit_lane_provider(item.get("openf1_session_key") if item.get("openf1_session_key") is not None else {
                    "gp": item.get("gp"),
                    "reference_year": item.get("openf1_reference_year"),
                })
            elif item.get("openf1_session_key") is not None:
                source = fetch_openf1_pit_lane_transit_v291(item["openf1_session_key"])
            else:
                try:
                    source = fetch_openf1_pit_lane_transit_v291(
                        gp=item.get("gp"),
                        reference_year=item.get("openf1_reference_year"),
                    )
                except (ValueError, RuntimeError, OSError) as error:
                    source_errors.append({
                        "gp": item.get("gp"), "source": "V291", "error": str(error)
                    })
                    copied_rounds.append(item)
                    continue
            if not isinstance(source, dict):
                raise ValueError("V291 pit-lane provider must return an object")
            value = _number(source.get("pit_lane_loss_s"))
            if value is None or value <= 0:
                raise ValueError("V291 provider returned an invalid pit_lane_loss_s")
            item["pit_lane_loss_s"] = value
            if "pit_lane_source" in source:
                if not isinstance(source["pit_lane_source"], dict):
                    raise ValueError("V291 pit_lane_source must be an object")
                item["pit_lane_source"] = dict(source["pit_lane_source"])
        copied_rounds.append(item)
    result["rounds"] = copied_rounds
    result["openf1_source_errors"] = list(result.get("openf1_source_errors", [])) + source_errors
    return result


__all__ = ["fetch_openf1_pit_lane_transit_v291", "bind_openf1_pit_lane_transit_v291"]
