"""V352 — sourced climatological rain priors for the two German GP sites.

This is a versioned overlay around V292. It does not edit V292's frozen
baseline. Monthly wet-day climatology is used as a transparent proxy for the
single race-session rain probability; it is not an event-specific forecast.
"""
from __future__ import annotations

import hashlib
import random
from typing import Any

from V292.procedural_race_weather_v292 import (
    ProceduralWeatherError,
    generate_race_weather_v292,
)

VERSION = "V352"
GERMAN_RAIN_PRIORS = {
    "Hockenheim": {
        "reference_edition": 2019,
        "reference_month": 7,
        "wet_day_probability_pct": 32.0,
        "dry_day_probability_pct": 68.0,
        "source": "WeatherSpark, July wet-day chance (>= 0.04 in / 1.016 mm)",
        "source_url": "https://weatherspark.com/m/60964/7/Average-Weather-in-July-in-Hockenheim-Baden-W%C3%BCrttemberg-Germany",
        "climate_normal": "monthly climatology, not the 2019 race observation",
        "calibration_note": "Use the July wet-day probability as a first-order proxy for the race session.",
    },
    "Nürburgring": {
        "reference_edition": 2020,
        "reference_month": 10,
        "wet_day_probability_pct": 27.0,
        "dry_day_probability_pct": 73.0,
        "source": "WeatherSpark, Nürburg autumn wet-day chance (>= 0.04 in / 1.016 mm)",
        "source_url": "https://weatherspark.com/s/54422/2/Average-Fall-Weather-in-N%C3%BCrburg-Rheinland-Pfalz-Germany",
        "climate_normal": "autumn seasonal climatology, October-specific value not separately exposed",
        "calibration_note": "Use the autumn daily wet-day chance as a proxy for the October race session; not an October-specific measurement.",
    },
}


class GermanWeatherCalibrationErrorV352(ValueError):
    """Invalid German race weather calibration input."""


def _rain_event(seed: int | str, gp: str, probability_pct: float) -> bool:
    payload = f"{VERSION}|{gp}|{type(seed).__name__}|{seed}".encode("utf-8")
    stable = int.from_bytes(hashlib.sha256(payload).digest()[:8], "big")
    return random.Random(stable).random() * 100 < probability_pct


def generate_german_race_weather_v352(
    gp: str, race_laps: int, seed: int | str
) -> dict[str, Any]:
    """Generate a deterministic dry-most-likely German race with wet uncertainty."""
    if gp not in GERMAN_RAIN_PRIORS:
        raise GermanWeatherCalibrationErrorV352(
            f"V352 only calibrates the German references: {tuple(GERMAN_RAIN_PRIORS)}"
        )
    if isinstance(seed, bool) or not isinstance(seed, (int, str)) or (isinstance(seed, str) and not seed):
        raise GermanWeatherCalibrationErrorV352("seed must be a non-empty string or integer")
    prior = GERMAN_RAIN_PRIORS[gp]
    rain = _rain_event(seed, gp, prior["wet_day_probability_pct"])
    result = generate_race_weather_v292(
        gp, race_laps, seed, rain_override=rain
    )
    result["version"] = VERSION
    result["climate_profile"] = dict(result["climate_profile"])
    result["climate_profile"]["rain_session_chance_pct"] = prior["wet_day_probability_pct"]
    result["rain_scenario_probability"] = {
        "wet_pct": prior["wet_day_probability_pct"],
        "dry_pct": prior["dry_day_probability_pct"],
        "event_selected": "RAIN" if rain else "DRY",
        "selection_method": "deterministic_seeded_bernoulli",
        "interpretation": "monthly/seasonal wet-day climatology used as race-session proxy",
    }
    result["climatology_reference"] = dict(prior)
    result["data_origin"] = "procedural_weather_with_sourced_climatological_rain_prior"
    result["historical_observation"] = False
    result["research_only"] = True
    result["V292_profile_mutated_at_runtime"] = False
    result["production_race_engine_modified"] = False
    return result


__all__ = [
    "VERSION", "GERMAN_RAIN_PRIORS", "GermanWeatherCalibrationErrorV352",
    "generate_german_race_weather_v352",
]
