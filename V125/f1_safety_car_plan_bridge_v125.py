"""V125 — seeded random Safety Car scenarios for engine QA only.

The generated event timing is deliberately synthetic and is NOT calibrated
from V124 historical samples. This module is a test harness, not a production
incident generator or game probability model. Production incident rates and
trigger rules require a separately approved design before activation.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from random import Random

from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, RaceResultV91
from f1_safety_car_orchestration_v98 import SafetyCarPlanV98
from f1_safety_car_schedule_v99 import SafetyCarIntervalV99, build_safety_car_schedule_v99
from f1_safety_car_live_plan_v102 import run_planned_safety_car_race_v102


@dataclass(frozen=True)
class SyntheticSafetyCarScenarioV125:
    config: RaceConfigV91
    plan: SafetyCarPlanV98
    seed: int
    note: str = (
        "Synthetic seeded QA scenario only. Not a historical replay, "
        "not a calibrated probability, and not enabled in production."
    )


@dataclass(frozen=True)
class SyntheticSafetyCarRunV125:
    scenario: SyntheticSafetyCarScenarioV125
    race: RaceResultV91


def build_synthetic_safety_car_scenario_v125(
    config: RaceConfigV91, *, seed: int | None = None
) -> SyntheticSafetyCarScenarioV125:
    """Create a reproducible but variable SC scenario for tests, not gameplay."""
    if config.race_laps < 6:
        raise ValueError("V125 QA scenario requires at least six race laps")
    actual_seed = config.seed if seed is None else seed
    if type(actual_seed) is not int:
        raise ValueError("V125 QA seed must be an integer")
    rng = Random(actual_seed)

    # Uniform scenario sampling is only for exercising engine paths. It is
    # explicitly not a frequency model and must not be used as game balance.
    deploy = rng.randint(1, config.race_laps - 4)
    max_duration = min(5, config.race_laps - deploy - 1)
    duration = rng.randint(2, max_duration)
    call_in = deploy + duration - 1
    restart = call_in + 1
    queue = deploy + 1

    interval = SafetyCarIntervalV99(
        deploy, call_in, f"synthetic-qa-seed-{actual_seed}"
    )
    schedule = build_safety_car_schedule_v99(config.race_laps, (interval,))
    plan = SafetyCarPlanV98(
        deploy_lap=deploy,
        queue_lap=queue,
        release_lapped_cars=False,
        call_in_lap=call_in,
        restart_lap=restart,
    )
    plan.validate(config.race_laps, schedule.safety_car_laps)
    return SyntheticSafetyCarScenarioV125(
        config=replace(config, safety_car_laps=schedule.safety_car_laps),
        plan=plan,
        seed=actual_seed,
    )


def run_synthetic_safety_car_scenario_v125(
    cars: tuple[RaceCarV91, ...], config: RaceConfigV91, *, seed: int | None = None
) -> SyntheticSafetyCarRunV125:
    """Exercise the V102 race loop with a synthetic QA event, never production."""
    scenario = build_synthetic_safety_car_scenario_v125(config, seed=seed)
    result = run_planned_safety_car_race_v102(cars, scenario.config, scenario.plan)
    return SyntheticSafetyCarRunV125(scenario=scenario, race=result.race)


__all__ = [
    "SyntheticSafetyCarScenarioV125",
    "SyntheticSafetyCarRunV125",
    "build_synthetic_safety_car_scenario_v125",
    "run_synthetic_safety_car_scenario_v125",
]
