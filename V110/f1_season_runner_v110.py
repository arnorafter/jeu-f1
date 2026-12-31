"""V110 — one-call execution and publication of an explicitly configured season.

This is the application-facing entry point: supplied Grand Prix plans are
simulated by V103, then the resulting official standings are exported by V109.
No race setup, calendar, tyre choice, event or sporting rule is invented here.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Sequence

from f1_safety_car_season_v103 import GrandPrixPlanV103, SeasonResultV103, run_safety_car_season_v103
from f1_season_export_v109 import export_live_season_v109


@dataclass(frozen=True)
class PublishedSeasonV110:
    season: SeasonResultV103
    dashboard_path: Path


def run_and_publish_season_v110(
    rounds: Sequence[GrandPrixPlanV103],
    destination: str | Path,
    *,
    plan_adjuster: Callable | None = None,
) -> PublishedSeasonV110:
    """Run the supplied season and publish only after all observed-result adjustments succeed."""
    plans = tuple(rounds)
    season = run_safety_car_season_v103(plans, plan_adjuster=plan_adjuster)
    dashboard_path = export_live_season_v109(season, destination)
    return PublishedSeasonV110(season, dashboard_path)


__all__ = ["PublishedSeasonV110", "run_and_publish_season_v110"]
