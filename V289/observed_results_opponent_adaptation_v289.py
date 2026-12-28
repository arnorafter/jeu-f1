"""V289 — adapt rival dry-tyre decisions from completed championship results.

Only official V95 classifications from already completed rounds are used.
The module changes rival pit-lap decisions, never the physical race model,
player strategy, compounds, stop counts, scoring or hidden setup information.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from typing import Any

from f1_integrated_race_engine_v91 import PitPlanV91
from V94.f1_tyre_strategy_v94 import validate_dry_strategy_v94
from V103.f1_safety_car_season_v103 import GrandPrixPlanV103
from V95.f1_race_classification_v95 import ClassifiedRaceV95
from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS
from V284.tyre_strategy_binding_v284 import validate_driver_tyre_strategy_v284

VERSION = "V289"


class ObservedResultsAdaptationError(ValueError):
    """Invalid prior race evidence or rival tyre-plan adaptation."""


def observed_team_ranks_v289(
    completed_races: Sequence[ClassifiedRaceV95],
) -> dict[str, int]:
    """Rank constructors by points already scored; tied totals share a rank."""
    races = tuple(completed_races)
    if not races:
        return {}
    totals = {team: 0.0 for team in OFFICIAL_TEAMS}
    starts = {team: 0 for team in OFFICIAL_TEAMS}
    for index, race in enumerate(races, 1):
        rows = tuple(getattr(race, "classification", ()))
        if len(rows) != 18 or len({row.car_id for row in rows}) != 18:
            raise ObservedResultsAdaptationError(
                f"Completed race {index} must contain 18 unique classified cars"
            )
        counts = {team: 0 for team in OFFICIAL_TEAMS}
        drivers = set()
        for row in rows:
            if row.team not in totals or not row.driver or row.driver in drivers:
                raise ObservedResultsAdaptationError(
                    f"Completed race {index} contains an invalid team or driver identity"
                )
            if isinstance(row.points, bool) or not isinstance(row.points, (int, float)):
                raise ObservedResultsAdaptationError(
                    f"Completed race {index} contains invalid awarded points"
                )
            drivers.add(row.driver)
            counts[row.team] += 1
            totals[row.team] += float(row.points)
            starts[row.team] += 1
        if set(counts.values()) != {3}:
            raise ObservedResultsAdaptationError(
                f"Completed race {index} must contain exactly three drivers per team"
            )
    if any(starts[team] != 3 * len(races) for team in OFFICIAL_TEAMS):
        raise ObservedResultsAdaptationError("Observed championship history is incomplete")
    # Average points per team start avoids bias if a future valid history has
    # a different number of completed starts per constructor.
    averages = {team: totals[team] / starts[team] for team in OFFICIAL_TEAMS}
    return {
        team: 1 + sum(value > averages[team] for value in averages.values())
        for team in OFFICIAL_TEAMS
    }


def _shift_laps(stops: list[dict[str, Any]], race_laps: int, offset: int) -> list[dict[str, Any]]:
    shifted = []
    for index, stop in enumerate(stops):
        minimum = 1 if not shifted else shifted[-1]["lap"] + 1
        maximum = race_laps - (len(stops) - index)
        lap = max(minimum, min(maximum, int(stop["lap"]) + offset))
        shifted.append({"lap": lap, "compound": stop["compound"]})
    return shifted


def adapt_rival_tyre_plan_v289(
    plan: GrandPrixPlanV103,
    completed_races: Sequence[ClassifiedRaceV95],
    player_team: str,
    opponent_strategy_provider: Callable,
    *,
    seed: int = 20261228,
) -> tuple[GrandPrixPlanV103, dict[str, Any]]:
    """Rebuild only rival tyre decisions using observed constructor standings."""
    if player_team not in OFFICIAL_TEAMS:
        raise ObservedResultsAdaptationError("V289 requires one of the six official player teams")
    if type(seed) is not int:
        raise ObservedResultsAdaptationError("V289 seed must be an integer")
    if not callable(opponent_strategy_provider):
        raise ObservedResultsAdaptationError("V289 requires the validated V288 rival strategy provider")
    history = tuple(completed_races)
    if not history:
        return plan, {
            "version": VERSION, "gp": plan.gp, "status": "no_prior_completed_results",
            "completed_rounds_used": 0, "team_ranks": {}, "pit_lap_offsets": {},
        }

    ranks = observed_team_ranks_v289(history)
    offsets = {
        team: (-1 if rank <= 2 else 1 if rank >= 5 else 0)
        for team, rank in ranks.items()
    }
    roster = {car.profile.driver: car for car in plan.cars}
    if len(roster) != 18 or {car.profile.team for car in plan.cars} != set(OFFICIAL_TEAMS):
        raise ObservedResultsAdaptationError("V289 requires the official 18-driver, six-team race roster")
    drivers_by_team = {
        team: tuple(driver for driver, car in roster.items() if car.profile.team == team)
        for team in OFFICIAL_TEAMS
    }
    if any(len(names) != 3 for names in drivers_by_team.values()):
        raise ObservedResultsAdaptationError("V289 requires exactly three drivers per team")

    player_ids = {car.car_id for car in plan.cars if car.profile.team == player_team}
    player_pits = [stop for stop in plan.config.pit_plans if stop.car_id in player_ids]
    choices: dict[str, dict[str, Any]] = {}
    for team in OFFICIAL_TEAMS:
        if team == player_team:
            continue
        names = drivers_by_team[team]
        try:
            raw_rows = opponent_strategy_provider(
                plan.gp, team, names, plan.config.race_laps, seed + len(history)
            )
        except Exception as error:
            raise ObservedResultsAdaptationError(
                f"{plan.gp}: V288 provider failed for {team}: {error}"
            ) from error
        if not isinstance(raw_rows, Mapping) or set(raw_rows) != set(names):
            raise ObservedResultsAdaptationError(
                f"{plan.gp}: V288 must decide for exactly three drivers of {team}"
            )
        for driver, raw in raw_rows.items():
            checked = validate_driver_tyre_strategy_v284(
                plan.gp, driver, raw, plan.config.race_laps
            )
            choices[driver] = {
                "starting_compound": checked["starting_compound"],
                "pit_stops": _shift_laps(
                    [dict(stop) for stop in checked["pit_stops"]],
                    plan.config.race_laps, offsets[team],
                ),
            }

    cars = tuple(
        replace(car, starting_compound=choices[car.profile.driver]["starting_compound"])
        if car.profile.team != player_team else car
        for car in plan.cars
    )
    car_id_by_driver = {car.profile.driver: car.car_id for car in cars}
    rival_pits = [
        PitPlanV91(stop["lap"], car_id_by_driver[driver], stop["compound"])
        for driver, choice in choices.items()
        for stop in choice["pit_stops"]
    ]
    config = replace(
        plan.config,
        pit_plans=tuple(sorted(player_pits + rival_pits, key=lambda stop: (stop.lap, stop.car_id))),
    )
    validate_dry_strategy_v94(cars, config)
    adapted = replace(plan, cars=cars, config=config)
    return adapted, {
        "version": VERSION,
        "gp": plan.gp,
        "status": "adapted_from_completed_results",
        "completed_rounds_used": len(history),
        "team_ranks": ranks,
        "pit_lap_offsets": offsets,
        "player_strategy_preserved": True,
        "rival_compounds_and_stop_counts_preserved": True,
        "physical_coefficients_changed": False,
        "future_results_used": False,
        "hidden_player_setup_or_optima_read": False,
    }


def build_observed_results_plan_adjuster_v289(
    player_team: str,
    opponent_strategy_provider: Callable,
    *,
    seed: int = 20261228,
) -> tuple[Callable, list[dict[str, Any]]]:
    """Create the V103 callback and a report list populated after each round."""
    reports: list[dict[str, Any]] = []

    def adjuster(plan: GrandPrixPlanV103, completed_races: tuple[ClassifiedRaceV95, ...]):
        adjusted, report = adapt_rival_tyre_plan_v289(
            plan, completed_races, player_team, opponent_strategy_provider,
            seed=seed,
        )
        reports.append(report)
        return adjusted

    return adjuster, reports


__all__ = [
    "VERSION", "ObservedResultsAdaptationError", "observed_team_ranks_v289",
    "adapt_rival_tyre_plan_v289", "build_observed_results_plan_adjuster_v289",
]
