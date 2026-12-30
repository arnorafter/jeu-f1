"""V102 — live V98 control-plan adapter for the V101 race loop.

The approved V98 plan is evaluated at each lap boundary by V101. This activates
only the existing Safety Car boolean in V40/V51 physics. It does not claim
field compression, physical Safety Car speed, passing geometry or restart
reordering, and it introduces no new sporting rules.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, RaceResultV91
from f1_safety_car_orchestration_v98 import SafetyCarPlanV98
from f1_event_driven_race_engine_v101 import simulate_event_driven_race_v101


@dataclass(frozen=True)
class SafetyCarTransitionV102:
    lap: int
    action: str
    active: bool


@dataclass(frozen=True)
class PlannedRaceResultV102:
    race: RaceResultV91
    transitions: Tuple[SafetyCarTransitionV102, ...]
    note: str


def run_planned_safety_car_race_v102(
    cars: tuple[RaceCarV91, ...],
    config: RaceConfigV91,
    plan: SafetyCarPlanV98 | None,
    starting_grid_order: tuple[str, ...] | None = None,
) -> PlannedRaceResultV102:
    """Run V101 with the caller-approved V98 plan evaluated live per lap."""
    if plan is None:
        race = simulate_event_driven_race_v101(cars, config, starting_grid_order=starting_grid_order)
        return PlannedRaceResultV102(
            race, (),
            "V102: no V98 plan supplied; V101's existing static/no-event behavior is preserved.",
        )

    plan.validate(config.race_laps, tuple(config.safety_car_laps))
    actions = {
        plan.deploy_lap: "DEPLOY",
        plan.queue_lap: "FORM_QUEUE_AND_RELEASE_LAPPED_CARS",
        plan.call_in_lap: "CALL_IN",
        plan.restart_lap: "RESTART",
    }
    transitions: list[SafetyCarTransitionV102] = []

    def event_source(lap: int, previous_snapshot):
        active = plan.deploy_lap <= lap < plan.restart_lap
        if lap in actions:
            transitions.append(SafetyCarTransitionV102(lap, actions[lap], active))
        return active

    race = simulate_event_driven_race_v101(cars, config, event_source, starting_grid_order=starting_grid_order)
    return PlannedRaceResultV102(
        race, tuple(transitions),
        "V102: V98 plan drives V101 at each lap boundary. Safety Car state reaches "
        "V51 driver decisions and V40 physical lap conditions. Full field compression, "
        "Safety Car speed, passing geometry and restart ordering are not implemented.",
    )


__all__ = [
    "SafetyCarTransitionV102", "PlannedRaceResultV102",
    "run_planned_safety_car_race_v102",
]
