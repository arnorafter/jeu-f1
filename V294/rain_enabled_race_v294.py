"""V294 — enable existing V40 rain physics through a guarded V91 adapter.

This release enables only the already implemented slick-in-rain physics.
It does NOT introduce intermediate/wet compounds or change any V40 coefficient.
"""
from __future__ import annotations

from dataclasses import replace
import math
from typing import Any, Mapping, Sequence

from f1_race_physics_v40 import Weather
from V292.procedural_race_weather_v292 import generate_race_weather_v292
from f1_integrated_race_engine_v91 import (
    RaceCarV91,
    RaceConfigV91,
    RaceResultV91,
    simulate_integrated_race_v91,
)

VERSION = "V294"


class RainRaceConfigErrorV294(ValueError):
    """Invalid per-lap rain schedule or unsupported wet-tyre scope."""


def _is_valid_rain_intensity(value: Any) -> bool:
    """Return False for invalid numeric values, including huge ints that overflow float conversion."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value) and 0 <= value <= 1
    except (OverflowError, TypeError, ValueError):
        return False


class RainEnabledRaceConfigV294(RaceConfigV91):
    """V91 race contract with per-lap rain passed to existing V40."""

    def validate(self, cars: Sequence[RaceCarV91]) -> None:
        if self.weather.rain_intensity != 0:
            raise RainRaceConfigErrorV294(
                "V294 requires static Weather.rain_intensity=0; use rain_by_lap"
            )
        if not isinstance(self.rain_by_lap, Mapping):
            raise RainRaceConfigErrorV294("rain_by_lap must be a lap-to-intensity mapping")
        if self.formation_lap and self.rain_by_lap:
            raise RainRaceConfigErrorV294("Formation lap cannot contain a race rain schedule")
        for lap, intensity in self.rain_by_lap.items():
            if type(lap) is not int or not 1 <= lap <= self.race_laps:
                raise RainRaceConfigErrorV294("Rain schedule lap must be within race distance")
            if not _is_valid_rain_intensity(intensity):
                raise RainRaceConfigErrorV294(
                    "Rain intensity must be a finite number from 0 to 1"
                )

        # V91's dry-only gate is bypassed only for the rain schedule. Every
        # other V91 validation remains in force.
        dry_shadow = replace(
            self,
            weather=replace(self.weather, rain_intensity=0.0),
            rain_by_lap={},
        )
        RaceConfigV91.validate(dry_shadow, cars)


def simulate_rain_enabled_race_v294(
    cars: Sequence[RaceCarV91],
    config: RainEnabledRaceConfigV294,
) -> RaceResultV91:
    """Run the unchanged V91 race loop with per-lap rain delivered to V40.

    V40's existing coefficients are used unchanged: slick grip loss, slick
    wear reduction, tyre cooling and fuel-burn reduction. Intermediate/wet
    tyre compounds remain unsupported and are not selectable.
    """
    if not isinstance(config, RainEnabledRaceConfigV294):
        raise TypeError("V294 requires RainEnabledRaceConfigV294")
    return simulate_integrated_race_v91(cars, config)


def rain_schedule_from_timeline_v294(
    weather_timeline: Mapping[str, Any] | Sequence[Mapping[str, Any]],
    rain_intensity: float,
) -> dict[int, float]:
    """Convert V292's explicit RAIN/NONE laps to V40 intensity inputs.

    Intensity is mandatory and caller-supplied. Track wetness is deliberately
    not converted into rain intensity because they are different quantities.
    """
    if not _is_valid_rain_intensity(rain_intensity):
        raise RainRaceConfigErrorV294("rain_intensity must be a finite number from 0 to 1")
    rows = weather_timeline.get("timeline") if isinstance(weather_timeline, Mapping) else weather_timeline
    if not isinstance(rows, (list, tuple)) or not rows:
        raise RainRaceConfigErrorV294("V292 weather timeline must contain lap rows")
    schedule: dict[int, float] = {}
    for expected_lap, row in enumerate(rows, 1):
        if not isinstance(row, Mapping) or type(row.get("lap")) is not int or row["lap"] != expected_lap:
            raise RainRaceConfigErrorV294("V292 timeline laps must be contiguous and start at lap 1")
        rainfall = row.get("rainfall")
        if rainfall not in ("RAIN", "NONE"):
            raise RainRaceConfigErrorV294("V292 timeline rainfall must be RAIN or NONE")
        if rainfall == "RAIN":
            schedule[expected_lap] = float(rain_intensity)
    return schedule


def simulate_procedural_weather_race_v294(
    cars: Sequence[RaceCarV91],
    config: RainEnabledRaceConfigV294,
    weather_timeline: Mapping[str, Any] | Sequence[Mapping[str, Any]],
    *,
    rain_intensity: float,
) -> RaceResultV91:
    """Run V91/V40 with V292 rain laps and an explicit intensity scenario."""
    if config.rain_by_lap:
        raise RainRaceConfigErrorV294(
            "Provide either a V292 timeline or a prebuilt rain_by_lap schedule, not both"
        )
    schedule = rain_schedule_from_timeline_v294(weather_timeline, rain_intensity)
    if len(weather_timeline["timeline"] if isinstance(weather_timeline, Mapping) else weather_timeline) != config.race_laps:
        raise RainRaceConfigErrorV294("V292 timeline length must match race_laps")
    prepared = replace(config, rain_by_lap=schedule)
    return simulate_rain_enabled_race_v294(cars, prepared)


__all__ = [
    "VERSION",
    "RainRaceConfigErrorV294",
    "RainEnabledRaceConfigV294",
    "simulate_rain_enabled_race_v294",
    "rain_schedule_from_timeline_v294",
    "simulate_procedural_weather_race_v294",
]
