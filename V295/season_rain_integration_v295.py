"""V295 — run procedural rain through every round of the official season.

The adapter keeps V117 plans and V103 classification/championship rules intact.
It replaces only the race config class with V294's guarded rain-enabled subtype;
all existing V91 validations and V40 coefficients remain active.
"""
from __future__ import annotations

from dataclasses import dataclass, replace, fields
from typing import Any, Callable, Mapping, Sequence

from f1_integrated_race_engine_v91 import RaceConfigV91
from f1_safety_car_season_v103 import (
    ClassifiedRaceV95,
    GrandPrixPlanV103,
    simulate_classified_safety_car_race_v103,
)
from f1_safety_car_live_plan_v102 import SafetyCarTransitionV102
from f1_season_championship_v96 import (
    SeasonChampionshipV96,
    build_season_championship_v96,
)
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V292.procedural_race_weather_v292 import generate_race_weather_v292
from V294.rain_enabled_race_v294 import (
    RainEnabledRaceConfigV294,
    RainRaceConfigErrorV294,
    rain_schedule_from_timeline_v294,
)

VERSION = "V295"


class SeasonRainIntegrationErrorV295(ValueError):
    """Invalid season plans or incomplete explicit rain-intensity inputs."""


@dataclass(frozen=True)
class RainEnabledSeasonResultV295:
    grand_prix_order: tuple[str, ...]
    classified_races: tuple[ClassifiedRaceV95, ...]
    safety_car_transitions: tuple[tuple[SafetyCarTransitionV102, ...], ...]
    championship: SeasonChampionshipV96
    weather_by_gp: Mapping[str, Mapping[str, Any]]
    completed_grands_prix: int


def _rain_config(plan: GrandPrixPlanV103, schedule: Mapping[int, float]) -> RainEnabledRaceConfigV294:
    values = {item.name: getattr(plan.config, item.name) for item in fields(RaceConfigV91)}
    values["rain_by_lap"] = dict(schedule)
    return RainEnabledRaceConfigV294(**values)


def simulate_rain_enabled_season_v295(
    plans: Sequence[GrandPrixPlanV103],
    *,
    rain_intensity_by_gp: Mapping[str, float],
    rain_override: bool | None = None,
    plan_adjuster: Callable | None = None,
) -> RainEnabledSeasonResultV295:
    """Simulate all 18 official GPs with deterministic V292 weather and V294 physics.

    A caller must explicitly supply one rain intensity for each GP whose
    generated timeline contains rain. Intensities are never inferred from
    track wetness. Explicit plan temperatures, tyre choices, pit plans,
    Safety Car plans, seeds and sporting rules are preserved.
    """
    plans = tuple(plans)
    if len(plans) != 18 or tuple(plan.gp for plan in plans) != OFFICIAL_GPS:
        raise SeasonRainIntegrationErrorV295(
            "V295 requires exactly the validated 18 Grand Prix plans in official order"
        )
    if not isinstance(rain_intensity_by_gp, Mapping):
        raise SeasonRainIntegrationErrorV295("rain_intensity_by_gp must be a mapping")

    first_roster = frozenset(
        (car.car_id, car.profile.driver, car.profile.team) for car in plans[0].cars
    )
    if len(first_roster) != 18:
        raise SeasonRainIntegrationErrorV295("V295 requires 18 unique cars in every GP")
    for plan in plans:
        roster = frozenset(
            (car.car_id, car.profile.driver, car.profile.team) for car in plan.cars
        )
        if len(roster) != 18 or roster != first_roster:
            raise SeasonRainIntegrationErrorV295(
                f"V295 {plan.gp}: driver/team roster differs from the season roster"
            )

    timelines: dict[str, dict[str, Any]] = {}
    schedules: dict[str, dict[int, float]] = {}
    rainy_gps: set[str] = set()
    for plan in plans:
        timeline = generate_race_weather_v292(
            plan.gp, plan.config.race_laps, plan.config.seed,
            rain_override=rain_override,
        )
        rows = timeline["timeline"]
        if any(row["rainfall"] == "RAIN" for row in rows):
            rainy_gps.add(plan.gp)
            if plan.gp not in rain_intensity_by_gp:
                raise SeasonRainIntegrationErrorV295(
                    f"V295 {plan.gp}: explicit rain intensity is required for a rainy GP"
                )
            intensity = rain_intensity_by_gp[plan.gp]
            try:
                schedule = rain_schedule_from_timeline_v294(timeline, intensity)
            except RainRaceConfigErrorV294 as error:
                raise SeasonRainIntegrationErrorV295(
                    f"V295 {plan.gp}: {error}"
                ) from error
        else:
            schedule = {}
        timelines[plan.gp] = timeline
        schedules[plan.gp] = schedule

    extra = set(rain_intensity_by_gp) - rainy_gps
    if extra:
        raise SeasonRainIntegrationErrorV295(
            "Rain intensities supplied for GPs without generated rain: "
            + ", ".join(sorted(extra))
        )

    classified: list[ClassifiedRaceV95] = []
    transitions: list[tuple[SafetyCarTransitionV102, ...]] = []
    for plan in plans:
        active_plan = plan
        if plan_adjuster is not None:
            active_plan = plan_adjuster(plan, tuple(classified))
            if not isinstance(active_plan, GrandPrixPlanV103):
                raise SeasonRainIntegrationErrorV295(
                    "V295 plan adjuster must return a GrandPrixPlanV103"
                )
            if active_plan.gp != plan.gp:
                raise SeasonRainIntegrationErrorV295(
                    "V295 plan adjuster cannot change the Grand Prix identity"
                )
            adjusted_roster = frozenset(
                (car.car_id, car.profile.driver, car.profile.team)
                for car in active_plan.cars
            )
            if len(adjusted_roster) != 18 or adjusted_roster != first_roster:
                raise SeasonRainIntegrationErrorV295(
                    "V295 plan adjuster cannot change the official driver/team roster"
                )
            if (
                replace(active_plan.config, pit_plans=plan.config.pit_plans) != plan.config
                or tuple(
                    replace(new_car, starting_compound=old_car.starting_compound)
                    for new_car, old_car in zip(active_plan.cars, plan.cars)
                ) != plan.cars
                or active_plan.safety_car_plan != plan.safety_car_plan
                or active_plan.historical_reference != plan.historical_reference
            ):
                raise SeasonRainIntegrationErrorV295(
                    "V295 plan adjuster may change only starting slicks and pit plans"
                )
        config = _rain_config(active_plan, schedules[plan.gp])
        active_plan = replace(active_plan, config=config)
        result = simulate_classified_safety_car_race_v103(
            active_plan.cars,
            active_plan.config,
            active_plan.gp,
            active_plan.safety_car_plan,
            active_plan.historical_reference,
        )
        classified.append(result.classified)
        transitions.append(result.transitions)

    championship = build_season_championship_v96(
        tuple((gp, race) for gp, race in zip(OFFICIAL_GPS, classified))
    )
    weather_report = {
        gp: {
            "version": "V292",
            "seed": timelines[gp]["seed"],
            "rain_scenario": timelines[gp]["rain_scenario"],
            "rain_window": timelines[gp]["rain_window"],
            "rain_by_lap": dict(schedules[gp]),
            "timeline": timelines[gp]["timeline"],
            "data_origin": timelines[gp]["data_origin"],
            "historical_observation": False,
            "deterministic": timelines[gp]["deterministic"],
        }
        for gp in OFFICIAL_GPS
    }
    return RainEnabledSeasonResultV295(
        OFFICIAL_GPS, tuple(classified), tuple(transitions), championship,
        weather_report, len(classified),
    )


__all__ = [
    "VERSION",
    "SeasonRainIntegrationErrorV295",
    "RainEnabledSeasonResultV295",
    "simulate_rain_enabled_season_v295",
]
