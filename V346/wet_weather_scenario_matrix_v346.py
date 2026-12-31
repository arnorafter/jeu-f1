"""V346 — deterministic catalogue of explicit wet-weather research scenarios.

The four profiles are controlled test inputs, not probabilities or approved game
rules. They reuse V344's exploratory water/compound model and preserve V255.
"""
from __future__ import annotations

from typing import Any, Mapping

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V344.wet_weather_research_v344 import simulate_wet_weather_scenario_v344

VERSION = "V346"
SCENARIO_PROFILES = {
    "brief_shower": {
        "description": "A short, moderate shower followed by a drying phase.",
        "rain_start_fraction": 0.40,
        "rain_end_fraction": 0.55,
        "rain_intensity": 0.65,
        "wind_drying": 0.35,
        "initial_water": 0.0,
    },
    "persistent_rain": {
        "description": "Sustained moderate rain over most of the race.",
        "rain_start_fraction": 0.20,
        "rain_end_fraction": 0.80,
        "rain_intensity": 0.45,
        "wind_drying": 0.10,
        "initial_water": 0.0,
    },
    "heavy_rain": {
        "description": "A concentrated period of heavy rain.",
        "rain_start_fraction": 0.30,
        "rain_end_fraction": 0.70,
        "rain_intensity": 0.90,
        "wind_drying": 0.0,
        "initial_water": 0.0,
    },
    "drying_track": {
        "description": "No new rain; retained water is progressively removed.",
        "rain_start_fraction": 1.0,
        "rain_end_fraction": 1.0,
        "rain_intensity": 0.0,
        "wind_drying": 0.80,
        "initial_water": 0.65,
    },
}


class WetScenarioMatrixErrorV346(ValueError):
    """Invalid V346 scenario matrix input."""


def build_scenario_inputs_v346(profile_name: str, race_laps: int) -> dict[str, Any]:
    if profile_name not in SCENARIO_PROFILES:
        raise WetScenarioMatrixErrorV346(f"unknown scenario profile: {profile_name!r}")
    if type(race_laps) is not int or race_laps < 4:
        raise WetScenarioMatrixErrorV346("race_laps must be an integer >= 4")
    profile = SCENARIO_PROFILES[profile_name]
    start = max(1, int(race_laps * profile["rain_start_fraction"]))
    end = min(race_laps, max(start, int(race_laps * profile["rain_end_fraction"])))
    rain = {}
    wind = {}
    for lap in range(1, race_laps + 1):
        active = profile["rain_intensity"] > 0 and start <= lap <= end
        rain[lap] = profile["rain_intensity"] if active else 0.0
        wind[lap] = profile["wind_drying"]
    return {
        "rain_intensity_by_lap": rain,
        "wind_drying_by_lap": wind,
        "initial_water": profile["initial_water"],
        "profile": profile_name,
    }


def build_wet_weather_scenario_matrix_v346(
    *,
    seed: int | str,
    race_laps_by_gp: Mapping[str, int],
    circuit_drainage_by_gp: Mapping[str, float] | None = None,
) -> dict[str, Any]:
    if set(race_laps_by_gp) != set(OFFICIAL_GPS):
        raise WetScenarioMatrixErrorV346("race_laps_by_gp must contain exactly the 18 official GPs")
    drainage = {gp: 0.5 for gp in OFFICIAL_GPS} if circuit_drainage_by_gp is None else circuit_drainage_by_gp
    if set(drainage) != set(OFFICIAL_GPS):
        raise WetScenarioMatrixErrorV346("circuit_drainage_by_gp must contain exactly the 18 official GPs")
    reports = {}
    for gp in OFFICIAL_GPS:
        laps = race_laps_by_gp[gp]
        if type(laps) is not int or laps < 4:
            raise WetScenarioMatrixErrorV346(f"{gp}: race_laps must be an integer >= 4")
        reports[gp] = {}
        for profile_name, profile in SCENARIO_PROFILES.items():
            inputs = build_scenario_inputs_v346(profile_name, laps)
            reports[gp][profile_name] = simulate_wet_weather_scenario_v344(
                gp,
                seed=f"{seed}|{gp}|{profile_name}",
                race_laps=laps,
                rain_intensity_by_lap=inputs["rain_intensity_by_lap"],
                wind_drying_by_lap=inputs["wind_drying_by_lap"],
                circuit_drainage=drainage[gp],
                initial_water=inputs["initial_water"],
            )
    return {
        "version": VERSION,
        "scenario_profile_names": list(SCENARIO_PROFILES),
        "official_gp_order": list(OFFICIAL_GPS),
        "gp_count": len(reports),
        "scenario_count": len(SCENARIO_PROFILES),
        "case_count": len(reports) * len(SCENARIO_PROFILES),
        "reports_by_gp": reports,
        "profile_definitions": {name: dict(profile) for name, profile in SCENARIO_PROFILES.items()},
        "research_only": True,
        "production_race_engine_modified": False,
        "approved_v255_windows_modified": False,
    }


__all__ = [
    "VERSION", "SCENARIO_PROFILES", "WetScenarioMatrixErrorV346",
    "build_scenario_inputs_v346", "build_wet_weather_scenario_matrix_v346",
]
