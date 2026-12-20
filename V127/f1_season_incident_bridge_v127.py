"""V127 — incident-driven V127 full-context incident integration into the frozen season pipeline.

V127 composes V92 vehicle preparation, V94 tyre validation, V127 full-context incident
observations and caller-owned Safety Car policy, V95 classification and V96
championship aggregation. It adds no incident probability or sporting rule.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91
from f1_integrated_race_v93 import IntegratedRaceV93
from f1_vehicle_potential_v92 import prepare_grid_v92
from f1_tyre_strategy_v94 import validate_dry_strategy_v94
from f1_race_classification_v95 import ClassifiedRaceV95, classify_race_v95
from f1_season_championship_v96 import SeasonChampionshipV96, build_season_championship_v96
from f1_incident_physical_context_v127 import (
    IncidentDrivenRaceResultV127, IncidentSourceV127, SafetyCarPolicyV127,
    run_incident_driven_race_v127,
)


@dataclass(frozen=True)
class ClassifiedIncidentRaceV127:
    classified: ClassifiedRaceV95
    incident_result: IncidentDrivenRaceResultV127
    note: str


@dataclass(frozen=True)
class GrandPrixPlanV127:
    gp: str
    cars: tuple[RaceCarV91, ...]
    config: RaceConfigV91
    incident_source: IncidentSourceV127
    safety_car_policy: SafetyCarPolicyV127


@dataclass(frozen=True)
class SeasonResultV127:
    classified_races: tuple[ClassifiedRaceV95, ...]
    incident_results: tuple[IncidentDrivenRaceResultV127, ...]
    championship: SeasonChampionshipV96


def simulate_classified_incident_race_v127(
    cars: Sequence[RaceCarV91], config: RaceConfigV91, gp: str, *,
    incident_source: IncidentSourceV127,
    safety_car_policy: SafetyCarPolicyV127,
) -> ClassifiedIncidentRaceV127:
    """Run one GP through V92/V94/V127/V95 without changing frozen rules."""
    if not isinstance(gp, str) or not gp.strip():
        raise ValueError("V127 Grand Prix name must be non-empty")
    tyre_allocation = validate_dry_strategy_v94(cars, config)
    prepared = prepare_grid_v92(cars, gp)
    live = run_incident_driven_race_v127(
        prepared.cars, config,
        incident_source=incident_source,
        safety_car_policy=safety_car_policy,
    )
    integrated = IntegratedRaceV93(gp, live.race, prepared.potentials, tyre_allocation)
    classified = classify_race_v95(integrated)
    return ClassifiedIncidentRaceV127(
        classified, live,
        "V127: V92 vehicle potential + V94 tyre validation + caller-owned V127 full-context "
        "incident source/Safety Car policy + unchanged V95 classification. "
        "No incident generation, probability, threshold or default policy is invented.",
    )


def run_incident_driven_season_v127(
    rounds: Sequence[GrandPrixPlanV127],
) -> SeasonResultV127:
    """Execute caller-configured incident-driven GPs and aggregate frozen V96 titles."""
    plans = tuple(rounds)
    if not plans:
        raise ValueError("V127 requires at least one Grand Prix plan")
    names = tuple(plan.gp for plan in plans)
    if any(not isinstance(name, str) or not name.strip() for name in names):
        raise ValueError("V127 Grand Prix names must be non-empty")
    if len(set(names)) != len(names):
        raise ValueError("V127 duplicate Grand Prix supplied")

    def signature(cars):
        if len(cars) != 18:
            raise ValueError("V127 requires exactly 18 cars in every Grand Prix")
        ids = [car.car_id for car in cars]
        if len(set(ids)) != 18:
            raise ValueError("V127 requires 18 unique car IDs in every Grand Prix")
        return frozenset((car.car_id, car.profile.driver, car.profile.team) for car in cars)

    reference = signature(plans[0].cars)
    for plan in plans[1:]:
        if signature(plan.cars) != reference:
            raise ValueError(f"V127 {plan.gp}: driver/team roster differs from the season roster")

    results = tuple(
        simulate_classified_incident_race_v127(
            plan.cars, plan.config, plan.gp,
            incident_source=plan.incident_source,
            safety_car_policy=plan.safety_car_policy,
        )
        for plan in plans
    )
    classified = tuple(item.classified for item in results)
    championship = build_season_championship_v96(
        tuple((plan.gp, item) for plan, item in zip(plans, classified))
    )
    return SeasonResultV127(
        classified, tuple(item.incident_result for item in results), championship
    )


__all__ = [
    "ClassifiedIncidentRaceV127", "GrandPrixPlanV127", "SeasonResultV127",
    "simulate_classified_incident_race_v127", "run_incident_driven_season_v127",
]
