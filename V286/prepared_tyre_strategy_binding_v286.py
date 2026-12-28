"""V286 — compose explicit player and rival tyre strategies onto prepared V103 plans.

The caller must inject the rival decision provider. V286 deliberately does not
invent pit laps, compounds, weather, degradation or pit-lane loss.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import replace
from typing import Any

from V91.f1_integrated_race_engine_v91 import PitPlanV91
from V94.f1_tyre_strategy_v94 import validate_dry_strategy_v94
from V103.f1_safety_car_season_v103 import GrandPrixPlanV103
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V284.tyre_strategy_binding_v284 import (
    TyreStrategyBindingError, validate_driver_tyre_strategy_v284,
)

VERSION = "V286"
StrategyProvider = Callable[[str, str, tuple[str, ...], int, int], Mapping[str, Any]]


class PreparedTyreStrategyBindingError(ValueError):
    """Invalid or incomplete strategy binding on prepared season plans."""


def bind_prepared_tyre_strategies_v286(
    plans: Any,
    player_team: str,
    player_strategies_by_gp: Any,
    opponent_strategy_provider: StrategyProvider,
    *,
    seed: int = 20261228,
    replace_existing_pit_plans: bool = False,
) -> tuple[tuple[GrandPrixPlanV103, ...], dict[str, Any]]:
    """Apply 18 explicit driver decisions per GP without rebuilding V257 plans."""
    ordered = tuple(plans) if isinstance(plans, (tuple, list)) else ()
    if tuple(plan.gp for plan in ordered) != OFFICIAL_GPS:
        raise PreparedTyreStrategyBindingError("V286 requires the complete prepared 18-GP season in official order")
    if player_team not in OFFICIAL_TEAMS:
        raise PreparedTyreStrategyBindingError("V286 player_team must be one of the six official teams")
    if not callable(opponent_strategy_provider):
        raise PreparedTyreStrategyBindingError("V286 requires an explicit rival tyre-strategy provider")
    if type(seed) is not int:
        raise PreparedTyreStrategyBindingError("V286 seed must be an integer")
    if type(replace_existing_pit_plans) is not bool:
        raise PreparedTyreStrategyBindingError("V286 replacement permission must be an explicit boolean")
    if not isinstance(player_strategies_by_gp, Mapping) or set(player_strategies_by_gp) != set(OFFICIAL_GPS):
        raise PreparedTyreStrategyBindingError("V286 requires explicit player strategies for all 18 Grand Prix")

    roster: dict[str, str] = {}
    for car in ordered[0].cars:
        if car.profile.driver in roster:
            raise PreparedTyreStrategyBindingError("V286 prepared roster contains duplicate drivers")
        roster[car.profile.driver] = car.profile.team
    if len(roster) != 18 or set(roster.values()) != set(OFFICIAL_TEAMS):
        raise PreparedTyreStrategyBindingError("V286 requires the official 18-driver, six-team roster")
    drivers_by_team = {
        team: tuple(driver for driver, owner in roster.items() if owner == team)
        for team in OFFICIAL_TEAMS
    }
    if any(len(names) != 3 for names in drivers_by_team.values()):
        raise PreparedTyreStrategyBindingError("V286 requires exactly three drivers per official team")

    result = []
    ai_calls = 0
    decision_count = 0
    pit_stop_count = 0
    for gp, plan in zip(OFFICIAL_GPS, ordered):
        if plan.config.pit_plans and not replace_existing_pit_plans:
            raise PreparedTyreStrategyBindingError(
                f"{gp}: V286 refuses to overwrite existing pit plans without explicit replacement permission"
            )
        race_laps = plan.config.race_laps
        player_rows = player_strategies_by_gp[gp]
        if not isinstance(player_rows, Mapping) or set(player_rows) != set(drivers_by_team[player_team]):
            raise PreparedTyreStrategyBindingError(f"{gp}: player must decide for exactly the three drivers of {player_team}")

        choices: dict[str, dict[str, Any]] = {}
        for driver, raw in player_rows.items():
            try:
                choices[driver] = validate_driver_tyre_strategy_v284(gp, driver, raw, race_laps)
            except TyreStrategyBindingError as error:
                raise PreparedTyreStrategyBindingError(str(error)) from error
            decision_count += 1

        for team in OFFICIAL_TEAMS:
            if team == player_team:
                continue
            names = drivers_by_team[team]
            try:
                rows = opponent_strategy_provider(gp, team, names, race_laps, seed)
            except Exception as error:
                raise PreparedTyreStrategyBindingError(
                    f"{gp}: rival tyre-strategy provider failed for {team}: {error}"
                ) from error
            if not isinstance(rows, Mapping) or set(rows) != set(names):
                raise PreparedTyreStrategyBindingError(
                    f"{gp}: AI policy for {team} must decide for exactly its three drivers"
                )
            for driver, raw in rows.items():
                try:
                    choices[driver] = validate_driver_tyre_strategy_v284(gp, driver, raw, race_laps)
                except TyreStrategyBindingError as error:
                    raise PreparedTyreStrategyBindingError(str(error)) from error
                decision_count += 1
            ai_calls += 1

        if set(choices) != set(roster) or len(choices) != 18:
            raise PreparedTyreStrategyBindingError(f"{gp}: exactly 18 explicit driver strategies are required")

        cars = tuple(
            replace(car, starting_compound=choices[car.profile.driver]["starting_compound"])
            for car in plan.cars
        )
        car_id_by_driver = {car.profile.driver: car.car_id for car in cars}
        pit_plans = tuple(
            PitPlanV91(
                lap=stop["lap"],
                car_id=car_id_by_driver[driver],
                compound=stop["compound"],
            )
            for driver, strategy in choices.items()
            for stop in strategy["pit_stops"]
        )
        config = replace(plan.config, pit_plans=pit_plans)
        validate_dry_strategy_v94(cars, config)
        result.append(replace(plan, cars=cars, config=config))
        pit_stop_count += len(pit_plans)

    return tuple(result), {
        "version": VERSION,
        "grand_prix_count": len(result),
        "driver_decisions": decision_count,
        "player_driver_decisions": 54,
        "opponent_team_policy_calls": ai_calls,
        "opponent_driver_decisions": 270,
        "explicit_pit_stops": pit_stop_count,
        "existing_pit_plans_replaced": replace_existing_pit_plans,
        "all_18_drivers_decide_each_gp": True,
        "two_slick_compounds_enforced_by_v94": True,
        "prepared_v257_setup_penalties_preserved": True,
        "weather_and_pit_lane_loss_changed": False,
        "hidden_optima_exposed_to_provider": False,
    }


__all__ = [
    "VERSION", "PreparedTyreStrategyBindingError", "bind_prepared_tyre_strategies_v286",
]
