"""V98 — explicit, deterministic post-simulation Safety Car race-control adapter.

This additive layer records V87 transitions against authentic V91 leader-clock
snapshots. It deliberately does not claim live neutralisation: V91 still consumes
an explicit static Safety Car lap schedule for physical effects.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

from f1_integrated_race_engine_v91 import (
    RaceCarV91, RaceConfigV91, RaceResultV91, simulate_integrated_race_v91,
)
from f1_race_control_session_v91 import RaceControlSessionV91
from f1_safety_car_control_v87 import SCFrame


@dataclass(frozen=True)
class SafetyCarPlanV98:
    deploy_lap: int
    queue_lap: int
    release_lapped_cars: bool
    call_in_lap: int
    restart_lap: int

    def validate(self, race_laps: int, safety_car_laps: Tuple[int, ...]) -> None:
        event_laps = (
            self.deploy_lap, self.queue_lap, self.queue_lap,
            self.call_in_lap, self.restart_lap,
        )
        if any(not isinstance(lap, int) for lap in event_laps):
            raise ValueError("Safety Car event laps must be integers")
        if not (1 <= self.deploy_lap < self.queue_lap < self.call_in_lap
                < self.restart_lap <= race_laps):
            raise ValueError("Safety Car event laps must be strictly ordered within the race")
        expected = tuple(range(self.deploy_lap, self.restart_lap))
        if tuple(sorted(set(safety_car_laps))) != expected:
            raise ValueError(
                "V98 control plan must match the explicit V91 Safety Car lap schedule "
                "from deployment through the lap before restart"
            )
        if len(set(event_laps)) != len(event_laps) - 1:
            raise ValueError("Safety Car control events contain duplicate laps")


@dataclass(frozen=True)
class SafetyCarEventV98:
    lap: int
    action: str
    frame: SCFrame
    release_lapped_cars_enabled: bool | None = None


@dataclass(frozen=True)
class ControlledRaceResultV98:
    race: RaceResultV91
    safety_car_events: Tuple[SafetyCarEventV98, ...]
    note: str


def run_controlled_race_v98(
    cars: tuple[RaceCarV91, ...],
    config: RaceConfigV91,
    plan: SafetyCarPlanV98 | None = None,
) -> ControlledRaceResultV98:
    """Simulate V91 and record explicit V87 transitions against real V91 snapshots.

    With no plan, this is a transparent wrapper around the existing V91 race.
    With a plan, every controller action is tied to a validated 18-car snapshot.
    The controller is post-simulation orchestration, not a live race-loop hook.
    """
    if plan is not None:
        plan.validate(config.race_laps, tuple(config.safety_car_laps))
    race = simulate_integrated_race_v91(cars, config)
    if plan is None:
        return ControlledRaceResultV98(
            race, (), "V98: no Safety Car control plan supplied; V91 result unchanged."
        )

    session = RaceControlSessionV91()
    events = (
        SafetyCarEventV98(plan.deploy_lap, "DEPLOY", session.deploy(race, plan.deploy_lap)),
        SafetyCarEventV98(plan.queue_lap, "FORM_QUEUE", session.form_queue(race, plan.queue_lap)),
        SafetyCarEventV98(
            plan.queue_lap, "RELEASE_LAPPED_CARS",
            session.release_lapped_cars(
                race, plan.queue_lap, enabled=plan.release_lapped_cars
            ),
            plan.release_lapped_cars,
        ),
        SafetyCarEventV98(plan.call_in_lap, "CALL_IN", session.call_in(race, plan.call_in_lap)),
        SafetyCarEventV98(plan.restart_lap, "RESTART", session.restart(race, plan.restart_lap)),
    )
    return ControlledRaceResultV98(
        race, events,
        "V98: explicit V87 control transitions recorded against authentic V91 snapshots. "
        "V91 physical neutralisation still uses the supplied static lap schedule; "
        "live mid-race intervention is not implemented.",
    )


__all__ = [
    "SafetyCarPlanV98", "SafetyCarEventV98", "ControlledRaceResultV98",
    "run_controlled_race_v98",
]
