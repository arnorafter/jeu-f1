"""V301 — V119-prepared rain-season launch, with the V118 readiness gate intact."""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Mapping

from V119.f1_season_launcher_v119 import prepare_season_plans_v119
from V292.procedural_race_weather_v292 import generate_race_weather_v292
from V296.rain_season_dashboard_v296 import (
    PublishedRainSeasonV296,
    publish_rain_enabled_season_v296,
)


@dataclass(frozen=True)
class RainSeasonLaunchV301:
    published: PublishedRainSeasonV296
    preparation: Mapping[str, Any]
    rain_intensity: float
    rain_override: bool | None


def _validate_weather_controls(rain_intensity: Any, rain_override: Any) -> float:
    if isinstance(rain_intensity, bool) or not isinstance(rain_intensity, (int, float)):
        raise ValueError("V301 requires an explicit numeric rain_intensity from 0 to 1")
    if not math.isfinite(rain_intensity) or not 0 <= rain_intensity <= 1:
        raise ValueError("V301 rain_intensity must be finite and between 0 and 1")
    if rain_override is not None and type(rain_override) is not bool:
        raise ValueError("V301 rain_override must be true, false, or null")
    return float(rain_intensity)


def launch_rain_season_v301(
    payload: Any,
    destination: str | Path,
    *,
    rain_intensity: float,
    rain_override: bool | None = None,
    opponent_tyre_strategy_provider=None,
    plan_adjuster: Callable | None = None,
) -> RainSeasonLaunchV301:
    """Prepare via V119, simulate via V295 and publish through V296.

    The one explicit rain_intensity is applied unchanged to every GP for which
    the deterministic V292 timeline contains rainfall. No intensity is inferred
    from track wetness. rain_override=None uses V292's seeded climate chance;
    True/False forces rain/dry for scenario testing and deliberate game setup.
    """
    intensity = _validate_weather_controls(rain_intensity, rain_override)
    plans, preparation = prepare_season_plans_v119(
        payload,
        opponent_tyre_strategy_provider=opponent_tyre_strategy_provider,
    )
    intensity_by_gp = {}
    for plan in plans:
        weather = generate_race_weather_v292(
            plan.gp, plan.config.race_laps, plan.config.seed,
            rain_override=rain_override,
        )
        if any(row["rainfall"] == "RAIN" for row in weather["timeline"]):
            intensity_by_gp[plan.gp] = intensity

    published = publish_rain_enabled_season_v296(
        plans,
        destination,
        rain_intensity_by_gp=intensity_by_gp,
        rain_override=rain_override,
        plan_adjuster=plan_adjuster,
    )
    return RainSeasonLaunchV301(
        published=published,
        preparation=preparation,
        rain_intensity=intensity,
        rain_override=rain_override,
    )


__all__ = ["RainSeasonLaunchV301", "launch_rain_season_v301"]
