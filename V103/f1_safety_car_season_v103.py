"""V103 — V102 Safety Car race to official V95 classification and V96 season.

This additive orchestration preserves the V92 vehicle preparation, V94 dry-tyre
validation, V95 points allocation and V96 championship aggregation. It changes
only which already-validated race engine executes each round.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any, Callable, Mapping, Sequence

from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91
from f1_integrated_race_v93 import IntegratedRaceV93
from f1_vehicle_potential_v92 import VehiclePotentialV92, prepare_grid_v92
from V319.frozen_driver_grid_bridge_v319 import apply_frozen_driver_chronometry_to_grid_v319
from f1_tyre_strategy_v94 import DryStrategyValidationV94, validate_dry_strategy_v94
from f1_race_classification_v95 import ClassifiedRaceV95, classify_race_v95
from f1_season_championship_v96 import SeasonChampionshipV96, build_season_championship_v96
from f1_safety_car_orchestration_v98 import SafetyCarPlanV98
from f1_safety_car_live_plan_v102 import run_planned_safety_car_race_v102


@dataclass(frozen=True)
class ClassifiedSafetyCarRaceV103:
    classified: ClassifiedRaceV95
    transitions: tuple
    note: str
    historical_reference: Mapping[str, Any] | None = None
    driver_chronometry_report: Mapping[str, Any] | None = None


@dataclass(frozen=True)
class GrandPrixPlanV103:
    gp: str
    cars: tuple[RaceCarV91, ...]
    config: RaceConfigV91
    safety_car_plan: SafetyCarPlanV98 | None = None
    historical_reference: Mapping[str, Any] | None = None


@dataclass(frozen=True)
class SeasonResultV103:
    classified_races: tuple[ClassifiedRaceV95, ...]
    safety_car_transitions: tuple[tuple, ...]
    championship: SeasonChampionshipV96
    historical_references: tuple[Mapping[str, Any] | None, ...] = ()


def simulate_classified_safety_car_race_v103(
    cars: Sequence[RaceCarV91],
    config: RaceConfigV91,
    gp: str,
    safety_car_plan: SafetyCarPlanV98 | None,
    historical_reference: Mapping[str, Any] | None = None,
) -> ClassifiedSafetyCarRaceV103:
    """Apply V92/V94, run V102 and award only the frozen V95 points."""
    if not isinstance(gp, str) or not gp.strip():
        raise ValueError("V103 Grand Prix name must be non-empty")
    tyre_allocation = validate_dry_strategy_v94(cars, config)
    prepared = prepare_grid_v92(cars, gp)
    driver_adjusted_cars, driver_chronometry_report = apply_frozen_driver_chronometry_to_grid_v319(
        prepared.cars, gp
    )
    live = run_planned_safety_car_race_v102(
        driver_adjusted_cars, config, safety_car_plan
    )
    integrated = IntegratedRaceV93(
        gp, live.race, prepared.potentials, tyre_allocation
    )
    classified = classify_race_v95(integrated)
    return ClassifiedSafetyCarRaceV103(
        classified, live.transitions,
         "V103: V92 vehicle potential + V318/V319 frozen driver chronometry + V94 tyre validation + V102 live Safety Car "
        "+ unchanged V95 classification and points. Historical telemetry is "
        "attached as reference metadata only; it does not alter physics or rules.",
        historical_reference, driver_chronometry_report,
    )


def run_safety_car_season_v103(
    rounds: Sequence[GrandPrixPlanV103],
    *,
    plan_adjuster: Callable[[GrandPrixPlanV103, tuple[ClassifiedRaceV95, ...]], GrandPrixPlanV103] | None = None,
) -> SeasonResultV103:
    """Run each supplied round; optional adjuster sees only completed prior classifications."""
    plans = tuple(rounds)
    if not plans:
        raise ValueError("V103 requires at least one Grand Prix plan")
    names = tuple(plan.gp for plan in plans)
    if any(not isinstance(name, str) or not name.strip() for name in names):
        raise ValueError("V103 Grand Prix names must be non-empty")
    if len(set(names)) != len(names):
        raise ValueError("V103 duplicate Grand Prix supplied")

    def roster_signature(cars):
        if len(cars) != 18:
            raise ValueError("V103 requires exactly 18 cars in every Grand Prix")
        ids = [car.car_id for car in cars]
        if len(set(ids)) != 18:
            raise ValueError("V103 requires 18 unique car IDs in every Grand Prix")
        return frozenset((car.car_id, car.profile.driver, car.profile.team) for car in cars)

    reference = roster_signature(plans[0].cars)
    for plan in plans[1:]:
        if roster_signature(plan.cars) != reference:
            raise ValueError(f"V103 {plan.gp}: driver/team roster differs from the season roster")

    results = []
    completed: list[ClassifiedRaceV95] = []
    for plan in plans:
        active_plan = plan
        if plan_adjuster is not None:
            active_plan = plan_adjuster(plan, tuple(completed))
            if not isinstance(active_plan, GrandPrixPlanV103):
                raise ValueError("V103 plan adjuster must return a GrandPrixPlanV103")
            if active_plan.gp != plan.gp:
                raise ValueError("V103 plan adjuster cannot change the Grand Prix identity")
            if roster_signature(active_plan.cars) != reference:
                raise ValueError("V103 plan adjuster cannot change the official driver/team roster")
            if (
                replace(active_plan.config, pit_plans=plan.config.pit_plans) != plan.config
                or tuple(
                    replace(new_car, starting_compound=old_car.starting_compound)
                    for new_car, old_car in zip(active_plan.cars, plan.cars)
                ) != plan.cars
                or active_plan.safety_car_plan != plan.safety_car_plan
                or active_plan.historical_reference != plan.historical_reference
            ):
                raise ValueError("V103 plan adjuster may change only starting slicks and pit plans")
        item = simulate_classified_safety_car_race_v103(
            active_plan.cars, active_plan.config, active_plan.gp,
            active_plan.safety_car_plan, active_plan.historical_reference,
        )
        results.append(item)
        completed.append(item.classified)
    results = tuple(results)
    classified = tuple(item.classified for item in results)
    championship = build_season_championship_v96(
        tuple((plan.gp, race) for plan, race in zip(plans, classified))
    )
    return SeasonResultV103(
        classified, tuple(item.transitions for item in results), championship,
        tuple(plan.historical_reference for plan in plans),
    )


__all__ = [
    "ClassifiedSafetyCarRaceV103", "GrandPrixPlanV103", "SeasonResultV103",
    "simulate_classified_safety_car_race_v103", "run_safety_car_season_v103",
]
