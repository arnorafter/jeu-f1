"""V290 — OpenF1 race-session weather adapter.

Fills missing weather only from an explicit session key or the opt-in V292
meeting-to-Race resolver. It never fabricates observations or rewrites V123.
"""
from __future__ import annotations

import json
import math
import statistics
from typing import Any, Callable

from V292.openf1_race_session_resolver_v292 import resolve_openf1_race_session_v292
from urllib.request import Request, urlopen


def _fetch_json(url: str, timeout_s: float = 12.0) -> Any:
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "jeu-f1-weather-source-v290"})
    with urlopen(request, timeout=timeout_s) as response:
        if response.status != 200:
            raise RuntimeError(f"OpenF1 weather request failed with HTTP {response.status}")
        return json.loads(response.read().decode("utf-8"))


def _finite_values(rows: list[dict[str, Any]], field: str) -> list[float]:
    values = []
    for row in rows:
        value = row.get(field)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            continue
        value = float(value)
        if math.isfinite(value):
            values.append(value)
    return values


def fetch_openf1_weather_v290(
    session_key: str | int | None = None,
    *,
    gp: str | None = None,
    reference_year: int | None = None,
    fetch_json: Callable[[str], Any] | None = None,
) -> dict[str, Any]:
    """Return median air/track temperatures using a session key or strict GP resolver."""
    request_json = fetch_json or _fetch_json
    if session_key is None:
        if not isinstance(gp, str) or not gp:
            raise ValueError("V290 requires a session_key or a GP for automatic session resolution")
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
            raise ValueError("V290 requires an explicit numeric OpenF1 session_key")
        session_url = f"https://api.openf1.org/v1/sessions?session_key={session_key}"
        session_payload = request_json(session_url)
        if not isinstance(session_payload, list):
            raise ValueError("V290 OpenF1 session response must be a list")
        sessions = [row for row in session_payload if isinstance(row, dict)]
        if len(sessions) != 1 or str(sessions[0].get("session_name", "")).casefold() != "race":
            raise ValueError(f"V290 session {session_key} must identify exactly one completed Race session")
        session = sessions[0]

    url = f"https://api.openf1.org/v1/weather?session_key={session_key}"
    payload = request_json(url)
    if not isinstance(payload, list):
        raise ValueError("V290 OpenF1 weather response must be a list")
    rows = [row for row in payload if isinstance(row, dict)]
    air = _finite_values(rows, "air_temperature")
    track = _finite_values(rows, "track_temperature")
    if not air or not track:
        raise ValueError(
            f"V290 session {session_key} has no complete air/track temperature observations"
        )
    dates = sorted(
        row["date"] for row in rows
        if isinstance(row.get("date"), str) and row["date"]
    )
    paired = sum(
        1 for row in rows
        if isinstance(row.get("air_temperature"), (int, float))
        and not isinstance(row.get("air_temperature"), bool)
        and math.isfinite(float(row["air_temperature"]))
        and isinstance(row.get("track_temperature"), (int, float))
        and not isinstance(row.get("track_temperature"), bool)
        and math.isfinite(float(row["track_temperature"]))
    )
    return {
        "air_temp_c": round(statistics.median(air), 3),
        "track_temp_c": round(statistics.median(track), 3),
        "weather_source": {
            "provider": "OpenF1",
            "endpoint": "weather",
            "session_key": str(session_key),
            "session_name": session.get("session_name"),
            "meeting_key": session.get("meeting_key"),
            "date_start": session.get("date_start"),
            "air_observations": len(air),
            "track_observations": len(track),
            "paired_observations": paired,
            "sample_count": paired,
            "first_observation": dates[0] if dates else None,
            "last_observation": dates[-1] if dates else None,
            "aggregation": "median_of_finite_session_observations",
        },
    }


def bind_openf1_weather_v290(
    payload: Any,
    *,
    weather_provider: Callable[[str | int], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Copy a season payload and fill only absent paired weather values.

    A session key is an explicit opt-in to a live OpenF1 lookup. Existing
    explicit temperatures always win; partial pairs are rejected.
    """
    if not isinstance(payload, dict):
        raise ValueError("V290 requires a season payload object")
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
        has_air = "air_temp_c" in item
        has_track = "track_temp_c" in item
        if has_air != has_track:
            raise ValueError(
                f"V290 {item.get('gp', 'round')} must provide both air_temp_c and track_temp_c"
            )
        session_key = item.get("openf1_session_key")
        auto_resolve = result.get("openf1_auto_resolve") is True
        if not has_air and (session_key is not None or auto_resolve):
            if weather_provider is not None:
                weather = weather_provider(session_key if session_key is not None else {
                    "gp": item.get("gp"),
                    "reference_year": item.get("openf1_reference_year"),
                })
            elif session_key is not None:
                weather = fetch_openf1_weather_v290(session_key)
            else:
                try:
                    weather = fetch_openf1_weather_v290(
                        gp=item.get("gp"),
                        reference_year=item.get("openf1_reference_year"),
                    )
                except (ValueError, RuntimeError, OSError) as error:
                    source_errors.append({
                        "gp": item.get("gp"), "source": "V290", "error": str(error)
                    })
                    copied_rounds.append(item)
                    continue
            if not isinstance(weather, dict):
                raise ValueError("V290 weather provider must return an object")
            for key in ("air_temp_c", "track_temp_c"):
                value = weather.get(key)
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                    raise ValueError(f"V290 provider returned an invalid {key}")
                item[key] = float(value)
            if "weather_source" in weather:
                item["weather_source"] = dict(weather["weather_source"])
        copied_rounds.append(item)
    result["rounds"] = copied_rounds
    result["openf1_source_errors"] = list(result.get("openf1_source_errors", [])) + source_errors
    return result


__all__ = ["fetch_openf1_weather_v290", "bind_openf1_weather_v290"]
