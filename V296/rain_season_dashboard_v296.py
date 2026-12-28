"""V296 — publish the V295 rainy championship through the existing V104 UI contract.

This is an additive bridge: V295 owns race execution, V95/V96 own sporting
results, V104 owns the dashboard schema. The weather report is attached as
additional metadata; existing dashboard fields and scoring are untouched.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Callable, Mapping

from f1_season_dashboard_v104 import build_season_dashboard_v104
from f1_safety_car_season_v103 import SeasonResultV103
from V295.season_rain_integration_v295 import (
    RainEnabledSeasonResultV295,
    simulate_rain_enabled_season_v295,
)


@dataclass(frozen=True)
class PublishedRainSeasonV296:
    season: RainEnabledSeasonResultV295
    dashboard_path: Path
    dashboard: Mapping[str, object]


def build_rain_season_dashboard_v296(
    season: RainEnabledSeasonResultV295,
    historical_references: tuple[Mapping | None, ...] = (),
) -> dict:
    """Project V295 results into V104 without changing its established fields."""
    if season.completed_grands_prix != 18:
        raise ValueError("V296 requires a completed 18-GP V295 season")
    if len(season.classified_races) != 18 or len(season.safety_car_transitions) != 18:
        raise ValueError("V296 requires 18 classifications and Safety Car groups")
    if tuple(season.grand_prix_order) != tuple(season.weather_by_gp):
        raise ValueError("V296 weather report must cover the official GP order exactly")

    v103_projection = SeasonResultV103(
        classified_races=season.classified_races,
        safety_car_transitions=season.safety_car_transitions,
        championship=season.championship,
        historical_references=historical_references,
    )
    dashboard = build_season_dashboard_v104(v103_projection)
    if dashboard["grand_prix_order"] != list(season.grand_prix_order):
        raise ValueError("V296 V104 dashboard order differs from V295 season order")
    dashboard["weather_by_gp"] = {
        gp: dict(season.weather_by_gp[gp]) for gp in season.grand_prix_order
    }
    dashboard["weather_integration"] = {
        "version": "V296",
        "weather_generator": "V292",
        "race_physics_adapter": "V294",
        "season_orchestrator": "V295",
        "deterministic": all(
            bool(season.weather_by_gp[gp].get("deterministic"))
            for gp in season.grand_prix_order
        ),
        "historical_observations_used_as_weather": False,
        "tyre_scope": "slicks_only",
    }
    json.dumps(dashboard, ensure_ascii=False, allow_nan=False, sort_keys=False)
    return dashboard


def publish_rain_enabled_season_v296(
    plans,
    destination: str | Path,
    *,
    rain_intensity_by_gp: Mapping[str, float],
    rain_override: bool | None = None,
    plan_adjuster: Callable | None = None,
    launch_metadata: Mapping[str, object] | None = None,
) -> PublishedRainSeasonV296:
    """Run V295, then atomically publish a V104-compatible dashboard with weather."""
    target = Path(destination)
    if target.suffix.lower() != ".json":
        raise ValueError("V296 destination must be a .json file")
    if target.exists():
        raise FileExistsError(
            "An active season dashboard already exists; archive it explicitly before publishing another season"
        )

    plans = tuple(plans)
    season = simulate_rain_enabled_season_v295(
        plans,
        rain_intensity_by_gp=rain_intensity_by_gp,
        rain_override=rain_override,
        plan_adjuster=plan_adjuster,
    )
    references = tuple(plan.historical_reference for plan in plans)
    dashboard = build_rain_season_dashboard_v296(season, references)
    if launch_metadata is not None:
        dashboard["season_launch_integration"] = dict(launch_metadata)
    target.parent.mkdir(parents=True, exist_ok=True)

    temporary_name = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="",
            dir=target.parent, prefix=f".{target.name}.", suffix=".tmp",
            delete=False,
        ) as temporary:
            temporary_name = temporary.name
            json.dump(dashboard, temporary, ensure_ascii=False, allow_nan=False, sort_keys=False)
            temporary.flush()
            os.fsync(temporary.fileno())
        # Hard-link publication is atomic and refuses to replace an existing season.
        os.link(temporary_name, target)
    finally:
        if temporary_name and os.path.exists(temporary_name):
            os.unlink(temporary_name)

    return PublishedRainSeasonV296(season, target, dashboard)


__all__ = [
    "PublishedRainSeasonV296",
    "build_rain_season_dashboard_v296",
    "publish_rain_enabled_season_v296",
]
