"""V290 — sourced historical race-weather extraction through OpenF1/FastF1."""
from __future__ import annotations
import math
import time
from statistics import median
from typing import Any
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272

_EVENT_NAMES = {
    "Abu Dhabi": "Abu Dhabi Grand Prix", "Mexico": "Mexico City Grand Prix",
    "Canada": "Canadian Grand Prix", "Brazil": "São Paulo Grand Prix",
    "Australia": "Australian Grand Prix", "Silverstone": "British Grand Prix",
    "Monza": "Italian Grand Prix", "Imola": "Emilia Romagna Grand Prix",
    "Espagne": "Spanish Grand Prix", "Autriche": "Austrian Grand Prix",
    "Hockenheim": "German Grand Prix", "Nürburgring": "Eifel Grand Prix",
    "Zandvoort": "Dutch Grand Prix", "Japon": "Japanese Grand Prix",
    "Belgique": "Belgian Grand Prix", "Bahreïn": "Bahrain Grand Prix",
    "États-Unis": "United States Grand Prix", "Chine": "Chinese Grand Prix",
}
# OpenF1's public weather history starts in 2023; older German references use FastF1.
_OPENF1_LOCATIONS = {
    "Abu Dhabi": ("United Arab Emirates", "Yas Marina"),
    "Mexico": ("Mexico", "Mexico City"),
    "Canada": ("Canada", "Montréal"),
    "Brazil": ("Brazil", "São Paulo"),
    "Australia": ("Australia", "Melbourne"),
    "Silverstone": ("United Kingdom", "Silverstone"),
    "Monza": ("Italy", "Monza"),
    "Imola": ("Italy", "Imola"),
    "Espagne": ("Spain", "Barcelona"),
    "Autriche": ("Austria", "Spielberg"),
    "Zandvoort": ("Netherlands", "Zandvoort"),
    "Japon": ("Japan", "Suzuka"),
    "Belgique": ("Belgium", "Spa-Francorchamps"),
    "Bahreïn": ("Bahrain", "Sakhir"),
    "États-Unis": ("United States", "Austin"),
    "Chine": ("China", "Shanghai"),
}
OPENF1_WEATHER_URL = "https://api.openf1.org/v1/weather"
OPENF1_SESSIONS_URL = "https://api.openf1.org/v1/sessions"
FASTF1_WEATHER_DOC = "https://docs.fastf1.dev/api_reference/weather_data.html"

def validate_weather_samples_v290(
    samples: list[dict[str, Any]], gp: str, season_year: int,
    source: str = "FastF1 historical F1 timing/weather feed",
    source_url: str = FASTF1_WEATHER_DOC,
) -> dict[str, Any]:
    if gp not in OFFICIAL_GPS:
        raise ValueError(f"V290 unknown GP: {gp!r}")
    if type(season_year) is not int or season_year < 2018:
        raise ValueError("V290 requires a supported historical season (2018+)")
    air, track = [], []
    for row in samples:
        if not isinstance(row, dict):
            continue
        a, t = row.get("AirTemp"), row.get("TrackTemp")
        if isinstance(a, bool) or isinstance(t, bool):
            continue
        try:
            a, t = float(a), float(t)
        except (TypeError, ValueError):
            continue
        if math.isfinite(a) and math.isfinite(t) and -20 <= a <= 60 and -20 <= t <= 80:
            air.append(a)
            track.append(t)
    if not air:
        raise ValueError(f"V290 no valid paired AirTemp/TrackTemp samples for {gp} {season_year}")
    return {
        "gp": gp, "season_year": season_year, "session": "R",
        "air_temp_c": round(median(air), 1),
        "track_temp_c": round(median(track), 1),
        "sample_count": len(air),
        "aggregation": "median_of_paired_race_session_weather_samples",
        "source": source, "source_url": source_url,
        "source_scope": "race_session_observations_not_practice_or_qualifying",
    }

_OPENF1_LAST_REQUEST_MONOTONIC: float | None = None


def _openf1_get_v290(requests: Any, url: str, *, params: dict[str, Any], timeout: int = 30) -> Any:
    """Throttle public API calls and retry transient HTTP 429 responses."""
    global _OPENF1_LAST_REQUEST_MONOTONIC
    for attempt in range(3):
        if _OPENF1_LAST_REQUEST_MONOTONIC is not None:
            delay = 2.1 - (time.monotonic() - _OPENF1_LAST_REQUEST_MONOTONIC)
            if delay > 0:
                time.sleep(delay)
        response = requests.get(url, params=params, timeout=timeout)
        _OPENF1_LAST_REQUEST_MONOTONIC = time.monotonic()
        if getattr(response, "status_code", None) == 429 and attempt < 2:
            headers = getattr(response, "headers", {}) or {}
            try:
                retry_after = max(2.1, float(headers.get("Retry-After", 0)))
            except (TypeError, ValueError):
                retry_after = 2.1 * (attempt + 1)
            time.sleep(retry_after)
            continue
        response.raise_for_status()
        return response
    raise RuntimeError(f"V290 OpenF1 request exhausted retries: {url}")


def load_openf1_weather_v290(gp: str) -> dict[str, Any]:
    """Load public OpenF1 Race weather for supported 2023+ reference editions."""
    year = get_official_race_distance_v272(gp)["reference_year"]
    if year < 2023:
        raise ValueError(f"OpenF1 historical weather coverage starts in 2023; {gp} reference is {year}")
    if gp not in _OPENF1_LOCATIONS:
        raise ValueError(f"V290 OpenF1 has no configured location for {gp!r}")
    try:
        import requests
    except ImportError as exc:
        raise RuntimeError("V290 OpenF1 provider requires requests") from exc
    country, location = _OPENF1_LOCATIONS[gp]
    response = _openf1_get_v290(
        requests, OPENF1_SESSIONS_URL,
        params={"year": year, "session_name": "Race", "country_name": country, "location": location},
        timeout=30,
    )
    response.raise_for_status()
    sessions = response.json()
    if not isinstance(sessions, list) or len(sessions) != 1:
        raise ValueError(f"V290 expected one OpenF1 Race session for {gp} {year}; got {len(sessions) if isinstance(sessions, list) else 'invalid payload'}")
    session_key = sessions[0].get("session_key")
    if not isinstance(session_key, int):
        raise ValueError(f"V290 OpenF1 returned no valid session_key for {gp} {year}")
    weather_response = _openf1_get_v290(
        requests, OPENF1_WEATHER_URL, params={"session_key": session_key}, timeout=30
    )
    weather_response.raise_for_status()
    rows = weather_response.json()
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"V290 OpenF1 returned no weather rows for {gp} {year}")
    samples = [
        {"AirTemp": row.get("air_temperature"), "TrackTemp": row.get("track_temperature")}
        for row in rows if isinstance(row, dict)
    ]
    return validate_weather_samples_v290(
        samples, gp, year, source="OpenF1 public historical race weather API",
        source_url="https://openf1.org/docs/",
    )

def load_race_weather_v290(gp: str) -> dict[str, Any]:
    if gp not in _EVENT_NAMES:
        raise ValueError(f"V290 no FastF1 event mapping for {gp!r}")
    year = get_official_race_distance_v272(gp)["reference_year"]
    if year >= 2023:
        return load_openf1_weather_v290(gp)
    try:
        import fastf1
    except ImportError as exc:
        raise RuntimeError("V290 requires fastf1 for pre-2023 historical weather") from exc
    session = fastf1.get_session(year, _EVENT_NAMES[gp], "R")
    session.load(telemetry=False, laps=False, weather=True, messages=False)
    weather = getattr(session, "weather_data", None)
    if weather is None or weather.empty:
        raise ValueError(f"V290 race weather unavailable for {gp} {year}")
    return validate_weather_samples_v290(
        weather[["AirTemp", "TrackTemp"]].to_dict(orient="records"), gp, year
    )

def build_race_weather_reference_v290() -> tuple[dict[str, Any], ...]:
    records = tuple(load_race_weather_v290(gp) for gp in OFFICIAL_GPS)
    if tuple(row["gp"] for row in records) != OFFICIAL_GPS:
        raise ValueError("V290 weather output must cover the exact official 18-GP calendar")
    return records

__all__ = ["FASTF1_WEATHER_DOC", "OPENF1_WEATHER_URL", "OPENF1_SESSIONS_URL",
           "validate_weather_samples_v290", "load_openf1_weather_v290",
           "load_race_weather_v290", "build_race_weather_reference_v290"]
