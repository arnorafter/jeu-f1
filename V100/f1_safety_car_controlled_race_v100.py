"""V100 — validated bridge from incident intervals to V98 race control.

This layer composes the explicit V99 schedule with the already validated V98
control plan. It does not infer sporting decisions or introduce live detection.
"""
from __future__ import annotations

from dataclasses import replace
from typing import Iterable

from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91
from f1_safety_car_orchestration_v98 import (
    ControlledRaceResultV98, SafetyCarPlanV98, run_controlled_race_v98,
)
from f1_safety_car_schedule_v99 import (
    SafetyCarIntervalV99, build_safety_car_schedule_v99,
)


def run_incident_controlled_race_v100(
    cars: tuple[RaceCarV91, ...],
    config: RaceConfigV91,
    incidents: Iterable[SafetyCarIntervalV99],
    control_plan: SafetyCarPlanV98,
) -> ControlledRaceResultV98:
    """Compose caller-approved incident intervals, physical schedule and control.

    The caller must provide both incident intervals and the explicit V98
    transition plan. V100 validates that both describe the same exact lap
    schedule before running V98. No automatic incident detection or new
    release/restart rule is introduced.
    """
    schedule = build_safety_car_schedule_v99(config.race_laps, incidents)
    configured = replace(config, safety_car_laps=schedule.safety_car_laps)
    control_plan.validate(configured.race_laps, configured.safety_car_laps)
    return run_controlled_race_v98(cars, configured, control_plan)


__all__ = ["run_incident_controlled_race_v100"]
