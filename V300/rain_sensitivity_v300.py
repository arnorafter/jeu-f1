"""V300 — isolated sensitivity study for explicit rain-intensity scenarios.

Scenario values are caller inputs for research only. This module does not define
or approve a production mapping from V292 track wetness to V40 rain intensity.
"""
from __future__ import annotations

import math
from statistics import mean
from typing import Any, Mapping, Sequence

from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91
from V299.live_rain_bridge_v299 import simulate_procedural_live_race_v299

VERSION = "V300"
CALIBRATION_STATUS = "EXPLORATORY_NOT_APPROVED"


class RainSensitivityErrorV300(ValueError):
    """Invalid sensitivity scenario input."""


def _validate_intensities_v300(intensities: Sequence[float]) -> tuple[float, ...]:
    if not isinstance(intensities, (list, tuple)) or not intensities:
        raise RainSensitivityErrorV300("Provide a non-empty explicit intensity scenario sequence")
    values: list[float] = []
    for value in intensities:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise RainSensitivityErrorV300("Scenario intensities must be numeric values")
        try:
            valid = math.isfinite(value) and 0.0 <= value <= 1.0
        except (OverflowError, TypeError, ValueError):
            valid = False
        if not valid:
            raise RainSensitivityErrorV300("Scenario intensities must be finite values from 0 to 1")
        values.append(float(value))
    if len(set(values)) != len(values):
        raise RainSensitivityErrorV300("Scenario intensities must be unique")
    return tuple(values)


def _mean_or_none(values: Sequence[float]) -> float | None:
    return round(mean(values), 9) if values else None


def _summarize_scenario_v300(result: Any, rain_laps: set[int], race_laps: int) -> dict[str, Any]:
    ledger = list(result.physics_ledger)
    standings = list(result.lap_standings)
    rainy_ledger = [row for row in ledger if row.lap in rain_laps]
    dry_ledger = [row for row in ledger if row.lap not in rain_laps]
    rainy_standings = [row for row in standings if row.lap in rain_laps]
    dry_standings = [row for row in standings if row.lap not in rain_laps]

    def ledger_metrics(rows: Sequence[Any]) -> dict[str, float | None]:
        return {
            "mean_tyre_wear_delta": _mean_or_none([row.tyre_wear_after - row.tyre_wear_before for row in rows]),
            "mean_fuel_burn_kg": _mean_or_none([row.fuel_before_kg - row.fuel_after_kg for row in rows]),
            "mean_tyre_physics_delta_s": _mean_or_none([row.tyre_physics_delta_s for row in rows]),
        }

    def standing_metrics(rows: Sequence[Any]) -> dict[str, float | None]:
        return {
            "mean_last_lap_s": _mean_or_none([row.last_lap_s for row in rows]),
            "mean_rubber_remaining_percent": _mean_or_none([row.rubber_remaining_percent for row in rows]),
            "mean_fuel_remaining_kg": _mean_or_none([row.fuel_remaining_kg for row in rows]),
        }

    return {
        "coverage": {
            "expected_cars": 18,
            "race_laps": race_laps,
            "physics_ledger_rows": len(ledger),
            "lap_standing_rows": len(standings),
            "final_standings": len(result.final_standings),
            "pit_events": len(result.pit_events),
        },
        "rain_laps": sorted(rain_laps),
        "rainy_laps": {"physics": ledger_metrics(rainy_ledger), "race": standing_metrics(rainy_standings)},
        "dry_laps": {"physics": ledger_metrics(dry_ledger), "race": standing_metrics(dry_standings)},
        "overall": {
            "mean_last_lap_s": _mean_or_none([row.last_lap_s for row in standings]),
            "mean_tyre_wear_delta": _mean_or_none([row.tyre_wear_after - row.tyre_wear_before for row in ledger]),
            "mean_fuel_burn_kg": _mean_or_none([row.fuel_before_kg - row.fuel_after_kg for row in ledger]),
            "mean_tyre_physics_delta_s": _mean_or_none([row.tyre_physics_delta_s for row in ledger]),
            "mean_final_elapsed_s": _mean_or_none([row.elapsed_s for row in result.final_standings]),
        },
    }


def run_rain_sensitivity_v300(
    cars: Sequence[RaceCarV91],
    base_config: RaceConfigV91,
    weather_timeline: Mapping[str, Any] | Sequence[Mapping[str, Any]],
    *,
    scenario_intensities: Sequence[float],
) -> dict[str, Any]:
    """Run identical live races for caller-supplied rain intensities.

    The timeline determines only which laps are marked RAIN. Each intensity is
    explicitly supplied by the caller and applied only to those laps. No
    intensity is inferred, defaulted, or persisted into production settings.
    """
    values = _validate_intensities_v300(scenario_intensities)
    rows = weather_timeline.get("timeline") if isinstance(weather_timeline, Mapping) else weather_timeline
    if not isinstance(rows, (list, tuple)) or len(rows) != base_config.race_laps:
        raise RainSensitivityErrorV300("Weather timeline length must match race distance")
    rain_laps: set[int] = set()
    for expected_lap, row in enumerate(rows, 1):
        if not isinstance(row, Mapping) or type(row.get("lap")) is not int or row["lap"] != expected_lap:
            raise RainSensitivityErrorV300("Weather timeline must contain contiguous ordered laps")
        if row.get("rainfall") not in ("RAIN", "NONE"):
            raise RainSensitivityErrorV300("Weather timeline rainfall must be RAIN or NONE")
        if row["rainfall"] == "RAIN":
            rain_laps.add(expected_lap)

    if len(cars) != 18:
        raise RainSensitivityErrorV300("Sensitivity study requires the official 18-car grid")

    scenarios = []
    for intensity in values:
        result = simulate_procedural_live_race_v299(
            cars, base_config, weather_timeline, rain_intensity=intensity
        )
        summary = _summarize_scenario_v300(result, rain_laps, base_config.race_laps)
        if summary["coverage"]["physics_ledger_rows"] != 18 * base_config.race_laps:
            raise RuntimeError("Incomplete 18-car physical ledger in sensitivity scenario")
        if summary["coverage"]["final_standings"] != 18:
            raise RuntimeError("Incomplete final standings in sensitivity scenario")
        scenarios.append({"rain_intensity_input": intensity, **summary})

    return {
        "version": VERSION,
        "calibration_status": CALIBRATION_STATUS,
        "production_parameters_changed": False,
        "track_wetness_converted": False,
        "wet_compounds_enabled": False,
        "rainfall_schedule_source": "V292 RAIN/NONE labels only",
        "temperature_timeline_applied": False,
        "wind_timeline_applied": False,
        "base_weather": {
            "air_temp_c": base_config.weather.air_temp_c,
            "track_temp_c": base_config.weather.track_temp_c,
            "static_rain_intensity": base_config.weather.rain_intensity,
        },
        "scenario_count": len(scenarios),
        "scenario_intensities_are_not_approved_defaults": True,
        "scenarios": scenarios,
    }


__all__ = [
    "VERSION", "CALIBRATION_STATUS", "RainSensitivityErrorV300",
    "run_rain_sensitivity_v300",
]
