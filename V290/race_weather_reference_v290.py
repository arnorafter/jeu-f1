"""V290 — sourced historical race-weather extraction through OpenF1/FastF1."""
from __future__ import annotations
import math
import time
import unicodedata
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
    "Canada": ("Canada", "Montreal"),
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
FASTF1_WEATHER_DOC = "https://docs.fastf1.dev/api_reference/weather_data.html"\n_OPENF1_SESSION_CACHE: dict[int, list[dict[str, Any]]] = {}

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

def _normalise_openf1_text(value: Any) -> str:
    raw = unicodedata.normalize("NFKD", str(value or ""))
    return "".join(ch for ch in raw if not unicodedata.combining(ch)).casefold().strip()


def _openf1_get_json_v290(requests_module: Any, url: str, params: dict[str, Any]) -> Any:
    """Retry transient OpenF1 rate limits without dropping the GP record."""
    response = None
    for attempt in range(4):
        response = requests_module.get(url, params=params, timeout=30)
        status = getattr(response, "status_code", 200)
        if status != 429:
            response.raise_for_status()
            return response.json()
        if attempt == 3:
            response.raise_for_status()
        retry_after = getattr(response, "headers", {}).get("Retry-After")
        try:
            delay = float(retry_after)
        except (TypeError, ValueError):
            delay = 2 ** attempt
        time.sleep(min(max(delay, 1.0), 15.0))
    raise RuntimeError("V290 OpenF1 retry loop ended unexpectedly")


def _openf1_race_session_v290(requests_module: Any, gp: str, year: int) -> dict[str, Any]:
    country, location = _OPENF1_LOCATIONS[gp]
    if year not in _OPENF1_SESSION_CACHE:
        rows = _openf1_get_json_v290(
            requests_module, OPENF1_SESSIONS_URL,
            {"year": year, "session_name": "Race"},
        )
        if not isinstance(rows, list):
            raise ValueError(f"V290 OpenF1 session index invalid for {year}")
        _OPENF1_SESSION_CACHE[year] = rows
    wanted_country = _normalise_openf1_text(country)
    wanted_location = _normalise_openf1_text(location)
    matches = [
        row for row in _OPENF1_SESSION_CACHE[year]
        if isinstance(row, dict)
        and _normalise_openf1_text(row.get("country_name")) == wanted_country
        and _normalise_openf1_text(row.get("location")) == wanted_location
    ]
    if len(matches) != 1:
        raise ValueError(
            f"V290 expected one OpenF1 Race session for {gp} {year}; "
            f"found {len(matches)} for {country}/{location}"
        )
    return matches[0]


def load_openf1_weather_v290(gp: str) -> dict[str, Any]:
    """Load public OpenF1 Race weather for supported 2023+ reference editions."""
    if gp not in _OPENF1_LOCATIONS:
        raise ValueError(f"V290 OpenF1 has no configured location for {gp!r}")
    year = get_official_race_distance_v272(gp)["reference_year"]
    if year < 2023:
        raise ValueError(f"OpenF1 historical weather coverage starts in 2023; {gp} reference is {year}")
    try:
        import requests
    except ImportError as exc:
        raise RuntimeError("V290 OpenF1 provider requires requests") from exc
    race_session = _openf1_race_session_v290(requests, gp, year)
    session_key = race_session.get("session_key")
    if not isinstance(session_key, int):
        raise ValueError(f"V290 OpenF1 returned no valid session_key for {gp} {year}")
    rows = _openf1_get_json_v290(
        requests, OPENF1_WEATHER_URL, {"session_key": session_key}
    )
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

