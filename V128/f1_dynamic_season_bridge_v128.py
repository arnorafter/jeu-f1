"""V128 — strict bridge from approved season inputs to dynamic V127 race plans.

V128 consumes the complete, explicit V117 race-input contract, rejects any
pre-programmed Safety Car schedule, and binds caller-owned incident and Safety
Car policies to every GP. It provides no production defaults and never reads
historical or QA incident events.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Sequence

from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91
from f1_safety_car_season_v103 import GrandPrixPlanV103
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V117.f1_season_plan_builder_v117 import build_season_plans_v117
from V127.f1_incident_physical_context_v127 import (
    IncidentSourceV127,
    SafetyCarPolicyV127,
)
from V127.f1_season_incident_bridge_v127 import (
    GrandPrixPlanV127,
    SeasonResultV127,
    run_incident_driven_season_v127,
)


@dataclass(frozen=True)
class DynamicGrandPrixInputV128:
    gp: str
    cars: tuple[RaceCarV91, ...]
    config: RaceConfigV91


@dataclass(frozen=True)
class PreparedDynamicSeasonV128:
    rounds: tuple[DynamicGrandPrixInputV128, ...]
    driver_count: int
    grand_prix_order: tuple[str, ...]
    note: str


IncidentSourceFactoryV128 = Callable[[str], IncidentSourceV127]
SafetyCarPolicyFactoryV128 = Callable[[str], SafetyCarPolicyV127]


def prepare_dynamic_season_inputs_v128(payload: object) -> PreparedDynamicSeasonV128:
    """Validate all 18 explicit race plans for dynamic, not pre-scheduled, SC.

    V117 remains the authoritative validator for the 18 drivers, base pace,
    fuel, compounds, pit plans, weather and race distances. V128 deliberately
    rejects its optional static Safety Car plan so the race can only receive
    decisions through the live V127 incident/policy interface.
    """
    plans = build_season_plans_v117(payload)
    if tuple(plan.gp for plan in plans) != OFFICIAL_GPS or len(plans) != 18:
        raise ValueError("V128 requires the complete validated 18-GP calendar")

    rounds = []
    reference_roster = None
    for plan in plans:
        if plan.safety_car_plan is not None or tuple(plan.config.safety_car_laps):
            raise ValueError(
                f"V128 {plan.gp}: pre-programmed Safety Car schedules are forbidden; "
                "omit the safety_car field and use the live V127 policy"
            )
        cars = tuple(plan.cars)
        if len(cars) != 18:
            raise ValueError(f"V128 {plan.gp}: expected exactly 18 cars")
        roster = frozenset((car.car_id, car.profile.driver, car.profile.team) for car in cars)
        if reference_roster is None:
            reference_roster = roster
        elif roster != reference_roster:
            raise ValueError(f"V128 {plan.gp}: roster differs from the season roster")
        rounds.append(DynamicGrandPrixInputV128(plan.gp, cars, plan.config))

    return PreparedDynamicSeasonV128(
        rounds=tuple(rounds),
        driver_count=18,
        grand_prix_order=OFFICIAL_GPS,
        note=(
            "18 V117 race plans validated for dynamic V127 execution. Static Safety Car "
            "schedules are rejected. No simulation or production incident policy was started."
        ),
    )


def bind_dynamic_policies_v128(
    prepared: PreparedDynamicSeasonV128,
    *,
    incident_source_factory: IncidentSourceFactoryV128,
    safety_car_policy_factory: SafetyCarPolicyFactoryV128,
) -> tuple[GrandPrixPlanV127, ...]:
    """Bind explicit caller-owned policies to all rounds; define no defaults."""
    if not isinstance(prepared, PreparedDynamicSeasonV128):
        raise TypeError("V128 requires a PreparedDynamicSeasonV128 input")
    if not callable(incident_source_factory) or not callable(safety_car_policy_factory):
        raise TypeError(
            "V128 requires explicit incident_source_factory and safety_car_policy_factory"
        )

    bound = []
    for item in prepared.rounds:
        source = incident_source_factory(item.gp)
        policy = safety_car_policy_factory(item.gp)
        if not callable(source):
            raise TypeError(f"V128 {item.gp}: incident source factory must return a callable")
        if not callable(policy):
            raise TypeError(f"V128 {item.gp}: Safety Car policy factory must return a callable")
        bound.append(GrandPrixPlanV127(item.gp, item.cars, item.config, source, policy))
    return tuple(bound)


def run_dynamic_season_v128(
    prepared: PreparedDynamicSeasonV128,
    *,
    incident_source_factory: IncidentSourceFactoryV128,
    safety_car_policy_factory: SafetyCarPolicyFactoryV128,
) -> SeasonResultV127:
    """Execute the season through V127 using only explicitly injected policies."""
    plans = bind_dynamic_policies_v128(
        prepared,
        incident_source_factory=incident_source_factory,
        safety_car_policy_factory=safety_car_policy_factory,
    )
    return run_incident_driven_season_v127(plans)


__all__ = [
    "DynamicGrandPrixInputV128",
    "PreparedDynamicSeasonV128",
    "IncidentSourceFactoryV128",
    "SafetyCarPolicyFactoryV128",
    "prepare_dynamic_season_inputs_v128",
    "bind_dynamic_policies_v128",
    "run_dynamic_season_v128",
]
