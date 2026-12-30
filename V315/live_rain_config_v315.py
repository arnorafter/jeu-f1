"""V315 — explicit V292-to-V40 rain physics bridge for the live V101 GP.

The bridge never derives rain intensity from track wetness. A rainy live GP
receives V40 intensity only when the game payload explicitly supplies
live_rain_intensity (0..1). Without it, the race remains playable but weather
is observational only and the report says so.
"""
from __future__ import annotations

from dataclasses import fields, replace
import math
from typing import Any, Mapping

from V101.f1_event_driven_race_engine_v101 import RaceConfigV91
from V294.rain_enabled_race_v294 import rain_schedule_from_timeline_v294

VERSION = "V315"


class LiveRainConfigErrorV315(ValueError):
    """Invalid or incomplete live rain-physics inputs."""


class LiveRainRaceConfigV315(RaceConfigV91):
    """V101-compatible config that opens only the existing V294/V40 rain path."""

    def validate(self, cars) -> None:
        schedule = self.rain_by_lap
        if not isinstance(schedule, Mapping):
            raise LiveRainConfigErrorV315("rain_by_lap must be a lap-to-intensity mapping")
        # Run every original V101 validation unchanged on a dry shadow config.
        dry_shadow = replace(self, rain_by_lap={})
        RaceConfigV91.validate(dry_shadow, cars)
        for lap, intensity in schedule.items():
            if type(lap) is not int or not 1 <= lap <= self.race_laps:
                raise LiveRainConfigErrorV315("Rain schedule lap must be within race distance")
            if not _valid_intensity(intensity):
                raise LiveRainConfigErrorV315("Rain intensity must be finite and between 0 and 1")


def _valid_intensity(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value) and 0 <= value <= 1
    except (OverflowError, TypeError, ValueError):
        return False


def prepare_live_rain_config_v315(
    base_config: RaceConfigV91,
    weather_report: Mapping[str, Any],
    *,
    rain_intensity: float | None = None,
) -> tuple[RaceConfigV91, dict[str, Any]]:
    """Bind generated rainy laps to V101 only with an explicit V40 intensity."""
    if not isinstance(weather_report, Mapping) or weather_report.get("version") != "V292":
        raise LiveRainConfigErrorV315("A deterministic V292 weather report is required")
    if weather_report.get("deterministic") is not True or weather_report.get("historical_observation") is not False:
        raise LiveRainConfigErrorV315("Weather provenance is not approved for V315")
    timeline = weather_report.get("timeline")
    if not isinstance(timeline, (list, tuple)) or len(timeline) != base_config.race_laps:
        raise LiveRainConfigErrorV315("Weather timeline must cover the complete live race")
    if rain_intensity is not None and not _valid_intensity(rain_intensity):
        raise LiveRainConfigErrorV315("live_rain_intensity must be finite and between 0 and 1")
    rainy_laps = tuple(
        row["lap"] for row in timeline
        if isinstance(row, Mapping) and row.get("rainfall") == "RAIN"
    )
    if not rainy_laps:
        return base_config, {
            "version": VERSION, "wet_race_enabled": False,
            "physics_applied": False, "reason": "generated timeline contains no rain",
            "rain_laps": [], "intensity_source": None,
        }
    if rain_intensity is None:
        return base_config, {
            "version": VERSION, "wet_race_enabled": False,
            "physics_applied": False,
            "reason": "rain intensity not explicitly supplied; weather remains observational",
            "rain_laps": list(rainy_laps), "intensity_source": None,
        }
    if not _valid_intensity(rain_intensity):
        raise LiveRainConfigErrorV315("live_rain_intensity must be finite and between 0 and 1")
    try:
        schedule = rain_schedule_from_timeline_v294(weather_report, float(rain_intensity))
    except ValueError as error:
        raise LiveRainConfigErrorV315(str(error)) from error
    values = {item.name: getattr(base_config, item.name) for item in fields(RaceConfigV91)}
    values["rain_by_lap"] = schedule
    live_config = LiveRainRaceConfigV315(**values)
    return live_config, {
        "version": VERSION, "wet_race_enabled": True,
        "physics_applied": True, "reason": "explicit V40 rain intensity applied on generated RAIN laps",
        "rain_laps": list(rainy_laps), "rain_by_lap": dict(schedule),
        "rain_intensity": float(rain_intensity),
        "intensity_source": "explicit_live_rain_intensity_payload",
        "wet_tyre_model": "slick_only_existing_V40_coefficients",
    }


__all__ = [
    "VERSION", "LiveRainConfigErrorV315", "LiveRainRaceConfigV315",
    "prepare_live_rain_config_v315",
]
