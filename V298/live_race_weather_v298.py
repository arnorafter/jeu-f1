"""V298 — expose deterministic V292 weather observations to live race sessions.

This adapter is observational only. It never translates wetness into V40 rain
intensity and never claims that wet-weather physics is active in V101.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from V292.procedural_race_weather_v292 import generate_race_weather_v292

VERSION = "V298"


class LiveWeatherErrorV298(ValueError):
    """Invalid generated weather report or lap observation."""


def prepare_live_weather_v298(gp: str, race_laps: int, seed: int | str) -> dict[str, Any]:
    """Generate the one deterministic weather timeline used by a live GP."""
    report = generate_race_weather_v292(gp, race_laps, seed)
    if report.get("version") != "V292" or report.get("deterministic") is not True:
        raise LiveWeatherErrorV298("V298 requires a deterministic V292 weather report")
    if report.get("historical_observation") is not False:
        raise LiveWeatherErrorV298("V298 accepts generated game weather only")
    if len(report.get("timeline", ())) != race_laps:
        raise LiveWeatherErrorV298("V292 weather timeline must cover the complete race")
    return report


def observe_live_weather_v298(report: Mapping[str, Any], lap: int) -> dict[str, Any]:
    """Return one current-lap weather row, never a future forecast."""
    if not isinstance(report, Mapping) or report.get("version") != "V292":
        raise LiveWeatherErrorV298("A V292 weather report is required")
    if report.get("deterministic") is not True or report.get("historical_observation") is not False:
        raise LiveWeatherErrorV298("Weather report provenance is not approved for V298")
    timeline = report.get("timeline")
    if not isinstance(timeline, (list, tuple)) or not timeline or type(lap) is not int or lap < 1:
        raise LiveWeatherErrorV298("A non-empty V292 timeline and positive lap are required")
    # A late race-control restart can extend the race beyond its scheduled
    # distance. No future weather is fabricated: hold the final generated
    # observation until the extended race ends.
    source_lap = min(lap, len(timeline))
    row = timeline[source_lap - 1]
    if not isinstance(row, Mapping) or row.get("lap") != source_lap:
        raise LiveWeatherErrorV298("V292 weather timeline is not contiguous")
    required = ("condition", "air_temp_c", "track_temp_c", "humidity_pct",
                "wind_kph", "track_wetness", "rainfall")
    if any(key not in row for key in required):
        raise LiveWeatherErrorV298("V292 weather row is incomplete")
    return {
        "version": VERSION,
        "source_version": "V292",
        "gp": report.get("gp"),
        "lap": lap,
        "weather_source_lap": source_lap,
        "extended_race_weather": lap > len(timeline),
        **{key: row[key] for key in required},
        "data_origin": "procedurally_generated_game_weather",
        "historical_observation": False,
        "physics_applied": False,
        "wet_tyre_physics_enabled": False,
    }


__all__ = ["VERSION", "LiveWeatherErrorV298", "prepare_live_weather_v298",
           "observe_live_weather_v298"]
