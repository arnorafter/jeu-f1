"""V290 — sourced historical race-weather extraction through FastF1."""
from __future__ import annotations
import math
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
FASTF1_WEATHER_DOC = "https://docs.fastf1.dev/api_reference/weather_data.html"

def validate_weather_samples_v290(samples: list[dict[str, Any]], gp: str,
                                  season_year: int) -> dict[str, Any]:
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
        "source": "FastF1 historical F1 timing/weather feed",
        "source_url": FASTF1_WEATHER_DOC,
        "source_scope": "race_session_observations_not_practice_or_qualifying",
    }

def load_race_weather_v290(gp: str) -> dict[str, Any]:
    if gp not in _EVENT_NAMES:
        raise ValueError(f"V290 no FastF1 event mapping for {gp!r}")
    year = get_official_race_distance_v272(gp)["reference_year"]
    try:
        import fastf1
    except ImportError as exc:
        raise RuntimeError("V290 requires the fastf1 package") from exc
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

__all__ = ["FASTF1_WEATHER_DOC", "validate_weather_samples_v290",
           "load_race_weather_v290", "build_race_weather_reference_v290"]
