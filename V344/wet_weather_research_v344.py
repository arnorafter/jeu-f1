"""V344 — exploratory wet-weather compound research bridge.

Replays the archived V46 research prototype without promoting its coefficients
to frozen game rules. Rainfall, retained water, V255 approved windows and V46
research rankings are reported as separate quantities.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Mapping

from V292.procedural_race_weather_v292 import generate_race_weather_v292
from V255.wet_tyre_windows_v255 import TYRE_WINDOWS, TRANSITION_BANDS

VERSION = "V344"
COMPOUNDS = ("Soft", "Medium", "Hard", "Intermediate", "Wet")

# Exact V46 research-prototype values. All are exploratory, not approved.
V46_RESEARCH_PARAMETERS = {
    "rain_gain_per_lap_at_full_rain": 0.075,
    "drying_sensitivity": 0.018,
    "temperature_drying_reference_c": 12.0,
    "wind_drying_coefficient": 0.012,
    "safety_car_drying_factor": 0.45,
    "default_circuit_drainage": 0.5,
    "effective_water_drainage_intercept": 1.15,
    "effective_water_drainage_slope": 0.55,
    "temperature_penalty_per_c": 0.012,
    "soft_water_coefficient": 13.0,
    "soft_water_exponent": 1.65,
    "medium_water_coefficient": 11.0,
    "medium_water_exponent": 1.55,
    "hard_water_coefficient": 10.0,
    "hard_water_exponent": 1.45,
    "intermediate_low_water_boundary": 0.22,
    "intermediate_high_water_boundary": 0.58,
    "intermediate_low_water_coefficient": 7.0,
    "intermediate_low_water_exponent": 1.25,
    "intermediate_high_water_coefficient": 5.2,
    "intermediate_high_water_exponent": 1.35,
    "wet_low_water_boundary": 0.52,
    "wet_high_water_boundary": 0.88,
    "wet_low_water_coefficient": 9.0,
    "wet_low_water_exponent": 1.5,
    "wet_high_water_coefficient": 1.2,
    "wet_high_water_exponent": 1.2,
    "relative_grip_loss_divisor": 15.0,
    "temperature_reference_c": 28.0,
}
V46_SOURCE = "F1_Race_Physics_V57_research_package.zip:F1_V52_work/f1_wet_weather_tyre_v46.py"
V46_STATUS = "EXPLORATORY_NOT_VALIDATED"


class WetWeatherResearchErrorV344(ValueError):
    """Invalid exploratory weather scenario."""


def _valid_finite_range(value: Any, low: float, high: float) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value) and low <= value <= high
    except (OverflowError, TypeError, ValueError):
        return False


@dataclass(frozen=True)
class WeatherLapV344:
    rain_intensity: float
    track_temp_c: float
    air_temp_c: float = 20.0
    wind_drying: float = 0.0
    safety_car: bool = False

    def validate(self) -> None:
        for label, value, low, high in (
            ("rain_intensity", self.rain_intensity, 0.0, 1.0),
            ("wind_drying", self.wind_drying, 0.0, 1.0),
            ("track_temp_c", self.track_temp_c, -10.0, 70.0),
            ("air_temp_c", self.air_temp_c, -10.0, 55.0),
        ):
            if not _valid_finite_range(value, low, high):
                raise WetWeatherResearchErrorV344(f"{label} must be finite and within {low}..{high}")


@dataclass
class TrackWaterStateV344:
    wetness: float = 0.0
    laps: int = 0

    def advance(self, weather: WeatherLapV344, *, drying_sensitivity: float = 0.018) -> float:
        weather.validate()
        if not 0 <= self.wetness <= 1:
            raise WetWeatherResearchErrorV344("wetness state must remain within 0..1")
        rain_gain = 0.075 * weather.rain_intensity
        temp_dry = max(0.0, weather.track_temp_c - 12.0) * drying_sensitivity / 100.0
        wind_dry = weather.wind_drying * 0.012
        sc_factor = 0.45 if weather.safety_car else 1.0
        self.wetness = max(0.0, min(1.0, self.wetness + rain_gain - (temp_dry + wind_dry) * sc_factor))
        self.laps += 1
        return self.wetness


def assess_compounds_v344(
    wetness: float, track_temp_c: float, *, circuit_drainage: float = 0.5
) -> tuple[dict[str, Any], ...]:
    """Rank the archived V46 exploratory compound-loss equations."""
    for label, value, low, high in (
        ("wetness", wetness, 0.0, 1.0),
        ("circuit_drainage", circuit_drainage, 0.0, 1.0),
        ("track_temp_c", track_temp_c, -10.0, 70.0),
    ):
        if not _valid_finite_range(value, low, high):
            raise WetWeatherResearchErrorV344(f"{label} outside supported range {low}..{high}")
    water = max(0.0, min(1.0, wetness * (1.15 - 0.55 * circuit_drainage)))
    temp_penalty = abs(track_temp_c - 28.0) * 0.012
    losses = {
        "Soft": 0.15 + 13.0 * water ** 1.65 + temp_penalty,
        "Medium": 0.22 + 11.0 * water ** 1.55 + temp_penalty * 0.9,
        "Hard": 0.35 + 10.0 * water ** 1.45 + temp_penalty * 0.8,
        "Intermediate": 0.75 + 7.0 * max(0.0, 0.22 - water) ** 1.25
            + 5.2 * max(0.0, water - 0.58) ** 1.35 + temp_penalty * 0.7,
        "Wet": 1.55 + 9.0 * max(0.0, 0.52 - water) ** 1.5
            + 1.2 * max(0.0, water - 0.88) ** 1.2 + temp_penalty * 0.6,
    }
    order = sorted(losses, key=lambda compound: (losses[compound], COMPOUNDS.index(compound)))
    return tuple({
        "compound": compound,
        "effective_water": round(water, 4),
        "estimated_loss_s": round(losses[compound], 3),
        "relative_grip": round(max(0.0, 1.0 - losses[compound] / 15.0), 4),
        "research_rank": order.index(compound) + 1,
    } for compound in COMPOUNDS)


def _approved_window_candidates(wetness_pct: float) -> tuple[str, ...]:
    for low, high, pair in TRANSITION_BANDS:
        if low < wetness_pct < high:
            distances = {
                name: max(0.0, TYRE_WINDOWS[name][0] - wetness_pct, wetness_pct - TYRE_WINDOWS[name][1])
                for name in pair
            }
            best = min(distances.values())
            return tuple(name for name in pair if abs(distances[name] - best) <= 1e-9)
    for name, (low, high) in TYRE_WINDOWS.items():
        if low <= wetness_pct <= high:
            return (name,)
    raise WetWeatherResearchErrorV344("approved wetness window input outside 0..100")


def simulate_wet_weather_scenario_v344(
    gp: str,
    *,
    seed: int | str,
    race_laps: int,
    rain_intensity_by_lap: Mapping[int, float],
    wind_drying_by_lap: Mapping[int, float] | None = None,
    circuit_drainage: float = 0.5,
    initial_water: float = 0.0,
) -> dict[str, Any]:
    """Run one explicit rain/drying scenario and compare research vs approved windows.

    Rain intensity is supplied explicitly per lap. Wind drying is also explicit;
    no conversion from V292 wind speed is invented. V292 supplies the temperatures
    and RAIN/NONE timing only.
    """
    if not isinstance(rain_intensity_by_lap, Mapping):
        raise WetWeatherResearchErrorV344("rain_intensity_by_lap must be a mapping")
    if type(race_laps) is not int or race_laps < 1:
        raise WetWeatherResearchErrorV344("race_laps must be a positive integer")
    expected = set(range(1, race_laps + 1))
    if set(rain_intensity_by_lap) != expected or any(type(key) is not int for key in rain_intensity_by_lap):
        raise WetWeatherResearchErrorV344("rain intensity must be supplied for every race lap")
    wind = {lap: 0.0 for lap in expected} if wind_drying_by_lap is None else wind_drying_by_lap
    if not isinstance(wind, Mapping) or set(wind) != expected or any(type(key) is not int for key in wind):
        raise WetWeatherResearchErrorV344("wind drying must be supplied for every lap")
    for label, value in (("initial_water", initial_water), ("circuit_drainage", circuit_drainage)):
        if not _valid_finite_range(value, 0.0, 1.0):
            raise WetWeatherResearchErrorV344(f"{label} must be finite and within 0..1")

    timeline = generate_race_weather_v292(gp, race_laps, seed, rain_override=True)
    state = TrackWaterStateV344(float(initial_water))
    laps = []
    transitions = []
    previous_rank = None
    aligned_laps = 0
    for row in timeline["timeline"]:
        lap = row["lap"]
        rain = rain_intensity_by_lap[lap]
        if not _valid_finite_range(rain, 0.0, 1.0):
            raise WetWeatherResearchErrorV344(f"lap {lap}: rain intensity must be finite and within 0..1")
        if (row["rainfall"] == "NONE" and rain != 0) or (row["rainfall"] == "RAIN" and rain <= 0):
            raise WetWeatherResearchErrorV344(f"lap {lap}: explicit rain intensity conflicts with V292 rainfall flag")
        conditions = WeatherLapV344(
            rain_intensity=float(rain),
            track_temp_c=float(row["track_temp_c"]),
            air_temp_c=float(row["air_temp_c"]),
            wind_drying=wind[lap],
        )
        water = state.advance(conditions)
        ranked = assess_compounds_v344(water, conditions.track_temp_c, circuit_drainage=circuit_drainage)
        best = ranked[0]["compound"]
        research_family = "DRY" if best in ("Soft", "Medium", "Hard") else best.upper()
        approved_candidates = _approved_window_candidates(water * 100)
        aligned = research_family in approved_candidates
        aligned_laps += int(aligned)
        if previous_rank is not None and best != previous_rank:
            transitions.append({"after_lap": lap - 1, "from": previous_rank, "to": best})
        laps.append({
            "lap": lap,
            "rainfall": row["rainfall"],
            "rain_intensity": float(rain),
            "track_temp_c": conditions.track_temp_c,
            "research_water_state": round(water, 4),
            "research_water_pct": round(water * 100, 2),
            "approved_v255_window_candidates": list(approved_candidates),
            "research_best_family": research_family,
            "cross_model_window_alignment": "ALIGNED" if aligned else "DIVERGENT",
            "research_compound_ranking": list(ranked),
            "research_best_compound": best,
            "status": V46_STATUS,
        })
        previous_rank = best

    return {
        "version": VERSION,
        "gp": gp,
        "seed": seed,
        "race_laps": race_laps,
        "source_model": V46_SOURCE,
        "source_model_status": V46_STATUS,
        "research_parameters": dict(V46_RESEARCH_PARAMETERS),
        "circuit_drainage": circuit_drainage,
        "initial_water": initial_water,
        "wind_drying_source": "explicit scenario input; no inference from wind speed",
        "lap_count": len(laps),
        "laps": laps,
        "research_compound_transition_count": len(transitions),
        "cross_model_aligned_lap_count": aligned_laps,
        "cross_model_alignment_pct": round(100.0 * aligned_laps / len(laps), 2),
        "cross_model_alignment_note": "Diagnostic only: V46 exploratory water and V255 approved windows are different model layers, not a validated accuracy score.",
        "research_compound_transitions": transitions,
        "approved_v255_windows_preserved": {name: list(bounds) for name, bounds in TYRE_WINDOWS.items()},
        "research_coefficients_promoted_to_game_rules": False,
        "production_race_engine_modified": False,
        "final_compound_choice_available": False,
        "status": "EXPLORATORY_SCENARIO_ONLY",
    }


def build_official_season_wet_scenarios_v344(
    *,
    seed: int | str,
    race_laps_by_gp: Mapping[str, int],
    rain_intensity_by_gp: Mapping[str, float],
    circuit_drainage_by_gp: Mapping[str, float] | None = None,
) -> dict[str, Any]:
    """Build deterministic wet-weather research scenarios for all 18 official GPs."""
    from V114.f1_new_game_setup_v114 import OFFICIAL_GPS

    if set(race_laps_by_gp) != set(OFFICIAL_GPS):
        raise WetWeatherResearchErrorV344("race_laps_by_gp must contain exactly the 18 official GPs")
    if set(rain_intensity_by_gp) != set(OFFICIAL_GPS):
        raise WetWeatherResearchErrorV344("rain_intensity_by_gp must contain exactly the 18 official GPs")
    drainage = {gp: 0.5 for gp in OFFICIAL_GPS} if circuit_drainage_by_gp is None else circuit_drainage_by_gp
    if set(drainage) != set(OFFICIAL_GPS):
        raise WetWeatherResearchErrorV344("circuit_drainage_by_gp must contain exactly the 18 official GPs")

    reports = {}
    for gp in OFFICIAL_GPS:
        laps = race_laps_by_gp[gp]
        timeline = generate_race_weather_v292(gp, laps, seed, rain_override=True)
        intensity = rain_intensity_by_gp[gp]
        schedule = {
            row["lap"]: (intensity if row["rainfall"] == "RAIN" else 0.0)
            for row in timeline["timeline"]
        }
        reports[gp] = simulate_wet_weather_scenario_v344(
            gp,
            seed=seed,
            race_laps=laps,
            rain_intensity_by_lap=schedule,
            circuit_drainage=drainage[gp],
        )
    return {
        "version": VERSION,
        "official_gp_order": list(OFFICIAL_GPS),
        "completed_gp_count": len(reports),
        "scenarios_by_gp": reports,
        "source_model_status": V46_STATUS,
        "research_coefficients_promoted_to_game_rules": False,
        "production_race_engine_modified": False,
    }




__all__ = [
    "VERSION", "COMPOUNDS", "V46_RESEARCH_PARAMETERS", "V46_SOURCE", "V46_STATUS",
    "WetWeatherResearchErrorV344", "WeatherLapV344", "TrackWaterStateV344",
    "assess_compounds_v344", "simulate_wet_weather_scenario_v344",
    "build_official_season_wet_scenarios_v344",
]

    "VERSION", "COMPOUNDS", "V46_RESEARCH_PARAMETERS", "V46_SOURCE", "V46_STATUS",
    "WetWeatherResearchErrorV344", "WeatherLapV344", "TrackWaterStateV344",
    "assess_compounds_v344", "simulate_wet_weather_scenario_v344",
]
