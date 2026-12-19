"""V97 — complete multi-GP season orchestration from race simulation to title tables.

Each round executes the existing frozen V92→V93→V95 pipeline. V96 then
aggregates only the official V95 points. No sporting rule or coefficient is
redefined here; every round starts from the supplied immutable race inputs.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91
from f1_race_classification_v95 import ClassifiedRaceV95, simulate_classified_race_v95
from f1_season_championship_v96 import SeasonChampionshipV96, build_season_championship_v96


@dataclass(frozen=True)
class GrandPrixPlanV97:
    gp: str
    cars: tuple[RaceCarV91, ...]
    config: RaceConfigV91


@dataclass(frozen=True)
class SeasonResultV97:
    classified_races: tuple[ClassifiedRaceV95, ...]
    championship: SeasonChampionshipV96


def _roster_signature(cars: Sequence[RaceCarV91]) -> frozenset[tuple[str, str, str]]:
    if len(cars) != 18:
        raise ValueError("V97 requires exactly 18 cars in every Grand Prix")
    ids = [car.car_id for car in cars]
    if len(set(ids)) != 18:
        raise ValueError("V97 requires 18 unique car IDs in every Grand Prix")
    return frozenset((car.car_id, car.profile.driver, car.profile.team) for car in cars)


def run_season_v97(rounds: Sequence[GrandPrixPlanV97]) -> SeasonResultV97:
    """Execute every supplied round and build official driver/team standings.

    Preflight checks run before any race simulation, preventing partial season
    execution for duplicate GP names or a changing 18-car driver/team roster.
    """
    plans = tuple(rounds)
    if not plans:
        raise ValueError("V97 requires at least one Grand Prix plan")

    names = tuple(plan.gp for plan in plans)
    if any(not isinstance(name, str) or not name.strip() for name in names):
        raise ValueError("V97 Grand Prix names must be non-empty")
    if len(set(names)) != len(names):
        raise ValueError("V97 duplicate Grand Prix supplied")

    reference_roster = _roster_signature(plans[0].cars)
    for plan in plans[1:]:
        if _roster_signature(plan.cars) != reference_roster:
            raise ValueError(f"V97 {plan.gp}: driver/team roster differs from the season roster")

    classified = tuple(
        simulate_classified_race_v95(plan.cars, plan.config, plan.gp)
        for plan in plans
    )
    championship = build_season_championship_v96(
        tuple((plan.gp, race) for plan, race in zip(plans, classified))
    )
    return SeasonResultV97(classified, championship)


__all__ = ["GrandPrixPlanV97", "SeasonResultV97", "run_season_v97"]
