"""V125 — bridge one verified historical Safety Car window to V98/V102.

The caller must select an incident explicitly. V125 does not choose between
multiple incidents, invent a release-lapped-cars decision, or change sporting
rules. It replaces only the per-race static Safety Car lap tuple and returns
the matching V98 plan for the existing V102/V103 execution path.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any, Mapping

from f1_integrated_race_engine_v91 import RaceConfigV91
from f1_safety_car_orchestration_v98 import SafetyCarPlanV98
from f1_safety_car_reference_v124 import SafetyCarWindowV124
from f1_safety_car_schedule_v99 import SafetyCarIntervalV99, build_safety_car_schedule_v99


@dataclass(frozen=True)
class HistoricalSafetyCarPlanV125:
    config: RaceConfigV91
    plan: SafetyCarPlanV98
    source_incident_id: str
    source_session_key: str


def _window_from_mapping(value: Mapping[str, Any]) -> SafetyCarWindowV124:
    required = ("start_lap", "end_lap", "source_session_key", "incident_id",
                "deployment_message", "call_in_message")
    missing = [key for key in required if key not in value]
    if missing:
        raise ValueError(f"V125 historical window is missing fields: {missing}")
    return SafetyCarWindowV124(**{key: value[key] for key in required})


def build_historical_safety_car_plan_v125(
    config: RaceConfigV91,
    selected_window: SafetyCarWindowV124 | Mapping[str, Any],
    *,
    queue_lap: int,
    release_lapped_cars: bool,
) -> HistoricalSafetyCarPlanV125:
    """Convert one explicitly selected V124 window into an executable V98 plan.

    The interval is inclusive and must leave room for queue, call-in and
    restart transitions. A one-lap neutralisation or a call-in on the final
    race lap cannot be represented by the existing validated V98 sequence and
    is rejected rather than approximated.
    """
    if type(queue_lap) is not int:
        raise ValueError("V125 requires an explicit integer queue_lap decision")
    if type(release_lapped_cars) is not bool:
        raise ValueError("V125 requires an explicit boolean release-lapped-cars decision")
    window = (
        selected_window if isinstance(selected_window, SafetyCarWindowV124)
        else _window_from_mapping(selected_window)
    )
    interval = SafetyCarIntervalV99(
        window.start_lap, window.end_lap, window.incident_id
    )
    interval.validate(config.race_laps)

    deploy = window.start_lap
    queue = queue_lap
    call_in = window.end_lap
    restart = call_in + 1
    if not (deploy < queue < call_in < restart <= config.race_laps):
        raise ValueError(
            "V125 interval cannot be represented by V98 deploy/queue/call-in/restart "
            "transitions without inventing a lap"
        )

    schedule = build_safety_car_schedule_v99(config.race_laps, (interval,))
    plan = SafetyCarPlanV98(
        deploy_lap=deploy,
        queue_lap=queue,
        release_lapped_cars=release_lapped_cars,
        call_in_lap=call_in,
        restart_lap=restart,
    )
    plan.validate(config.race_laps, schedule.safety_car_laps)
    updated_config = replace(config, safety_car_laps=schedule.safety_car_laps)
    return HistoricalSafetyCarPlanV125(
        config=updated_config,
        plan=plan,
        source_incident_id=window.incident_id,
        source_session_key=window.source_session_key,
    )


def attach_historical_safety_car_to_gp_v125(
    grand_prix_plan,
    selected_window: SafetyCarWindowV124 | Mapping[str, Any],
    *,
    queue_lap: int,
    release_lapped_cars: bool,
):
    """Return a V103 GrandPrixPlanV103 carrying the selected historical SC plan."""
    required = ("gp", "cars", "config")
    if any(not hasattr(grand_prix_plan, name) for name in required):
        raise ValueError("V125 requires an existing V103 GrandPrixPlanV103")
    prepared = build_historical_safety_car_plan_v125(
        grand_prix_plan.config, selected_window,
        queue_lap=queue_lap,
        release_lapped_cars=release_lapped_cars,
    )
    return replace(
        grand_prix_plan,
        config=prepared.config,
        safety_car_plan=prepared.plan,
    )


__all__ = [
    "HistoricalSafetyCarPlanV125",
    "build_historical_safety_car_plan_v125",
    "attach_historical_safety_car_to_gp_v125",
]
