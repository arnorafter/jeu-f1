"""V299 — guarded V294 rain physics adapter for the live V101 race loop.

The caller must provide an explicit rain intensity or per-lap schedule. This
module does not infer V40 rain intensity from V292 track wetness.
"""
from __future__ import annotations

from dataclasses import fields
from typing import Any, Mapping, Sequence

from V294.rain_enabled_race_v294 import (
    RainEnabledRaceConfigV294,
    rain_schedule_from_timeline_v294,
)
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, RaceResultV91
from V101.f1_event_driven_race_engine_v101 import simulate_event_driven_race_v101

VERSION = "V299"


class LiveRainBridgeErrorV299(ValueError):
    """Invalid or ambiguous live V101/V294 rain bridge input."""


def _rain_config_v299(base_config: RaceConfigV91, rain_by_lap: Mapping[int, float]) -> RainEnabledRaceConfigV294:
    if not isinstance(base_config, RaceConfigV91):
        raise TypeError("V299 requires the validated V91 race configuration")
    if base_config.rain_by_lap:
        raise LiveRainBridgeErrorV299("Base config already has a rain schedule; provide one source only")
    if not isinstance(rain_by_lap, Mapping):
        raise LiveRainBridgeErrorV299("An explicit per-lap rain schedule is required")
    values = {item.name: getattr(base_config, item.name) for item in fields(RaceConfigV91)}
    values["rain_by_lap"] = dict(rain_by_lap)
    return RainEnabledRaceConfigV294(**values)


def simulate_live_race_with_rain_schedule_v299(
    cars: Sequence[RaceCarV91],
    base_config: RaceConfigV91,
    rain_by_lap: Mapping[int, float],
    *,
    event_source=None,
    event_context_source=None,
    lap_control_source=None,
) -> RaceResultV91:
    """Run the V101 live/event-driven loop with the guarded V294 rain config."""
    config = _rain_config_v299(base_config, rain_by_lap)
    return simulate_event_driven_race_v101(
        cars, config,
        event_source=event_source,
        event_context_source=event_context_source,
        lap_control_source=lap_control_source,
    )


def simulate_procedural_live_race_v299(
    cars: Sequence[RaceCarV91],
    base_config: RaceConfigV91,
    weather_timeline: Mapping[str, Any] | Sequence[Mapping[str, Any]],
    *,
    rain_intensity: float,
    event_source=None,
    event_context_source=None,
    lap_control_source=None,
) -> RaceResultV91:
    """Convert explicit V292 RAIN laps using caller-approved intensity, then run V101."""
    if base_config.rain_by_lap:
        raise LiveRainBridgeErrorV299("Provide either a V292 timeline or a base rain schedule, not both")
    schedule = rain_schedule_from_timeline_v294(weather_timeline, rain_intensity)
    rows = weather_timeline.get("timeline") if isinstance(weather_timeline, Mapping) else weather_timeline
    if len(rows) != base_config.race_laps:
        raise LiveRainBridgeErrorV299("V292 timeline length must match the live race distance")
    return simulate_live_race_with_rain_schedule_v299(
        cars, base_config, schedule,
        event_source=event_source,
        event_context_source=event_context_source,
        lap_control_source=lap_control_source,
    )


__all__ = [
    "VERSION", "LiveRainBridgeErrorV299",
    "simulate_live_race_with_rain_schedule_v299",
    "simulate_procedural_live_race_v299",
]
