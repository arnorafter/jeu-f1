"""V294 — enable existing V40 rain physics through a guarded V91 adapter.

This release enables only the already implemented slick-in-rain physics.
It does NOT introduce intermediate/wet compounds or change any V40 coefficient.
"""
from __future__ import annotations

from dataclasses import replace
import math
from typing import Mapping, Sequence

from f1_race_physics_v40 import Weather
from f1_integrated_race_engine_v91 import (
    RaceCarV91,
    RaceConfigV91,
    RaceResultV91,
    simulate_integrated_race_v91,
)

VERSION = "V294"


class RainRaceConfigErrorV294(ValueError):
    """Invalid per-lap rain schedule or unsupported wet-tyre scope."""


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
            if (isinstance(intensity, bool) or not isinstance(intensity, (int, float))
                    or not math.isfinite(intensity) or not 0 <= intensity <= 1):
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


__all__ = [
    "VERSION",
    "RainRaceConfigErrorV294",
    "RainEnabledRaceConfigV294",
    "simulate_rain_enabled_race_v294",
]
