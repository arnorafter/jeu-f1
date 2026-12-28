"""V284 — per-GP tyre-strategy decisions for the human and five rival teams.

This is an adapter, not a strategy oracle: player choices are explicit and the
five AI decisions must come from an injected policy. No compound, pit lap,
weather, degradation threshold, or pit-loss value is fabricated here.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from copy import deepcopy
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS, load_official_roster_v114
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V117.f1_season_plan_builder_v117 import build_season_plans_v117

VERSION = "V284"
SLICK_COMPOUNDS = ("Soft", "Medium", "Hard")
StrategyProvider = Callable[[str, str, tuple[str, ...], int, int], Mapping[str, Any]]


class TyreStrategyBindingError(ValueError):
    """Invalid or incomplete per-GP tyre-strategy decision."""


def _validate_driver_strategy(gp: str, driver: str, raw: Any, race_laps: int) -> dict[str, Any]:
    if not isinstance(raw, Mapping):
        raise TyreStrategyBindingError(f"{gp}: {driver} strategy must be an object")
    if set(raw) != {"starting_compound", "pit_stops"}:
        raise TyreStrategyBindingError(
            f"{gp}: {driver} strategy must contain exactly starting_compound and pit_stops"
        )
    start = raw["starting_compound"]
    if start not in SLICK_COMPOUNDS:
        raise TyreStrategyBindingError(f"{gp}: {driver} starting compound must be Soft, Medium or Hard")
    stops = raw["pit_stops"]
    if not isinstance(stops, list):
        raise TyreStrategyBindingError(f"{gp}: {driver} pit_stops must be an explicit list")
    if len(stops) > 3:
        raise TyreStrategyBindingError(f"{gp}: {driver} exceeds the four-set race slick allocation")
    normalized = []
    seen_laps = set()
    for stop in stops:
        if not isinstance(stop, Mapping) or set(stop) != {"lap", "compound"}:
            raise TyreStrategyBindingError(f"{gp}: {driver} pit stop requires exactly lap and compound")
        lap, compound = stop["lap"], stop["compound"]
        if type(lap) is not int or not 1 <= lap < race_laps:
            raise TyreStrategyBindingError(f"{gp}: {driver} pit lap must be an integer before the final lap")
        if lap in seen_laps:
            raise TyreStrategyBindingError(f"{gp}: {driver} has duplicate pit stops on lap {lap}")
        if compound not in SLICK_COMPOUNDS:
            raise TyreStrategyBindingError(f"{gp}: {driver} pit compound must be Soft, Medium or Hard")
        seen_laps.add(lap)
        normalized.append({"lap": lap, "compound": compound})
    compounds = {start, *(stop["compound"] for stop in normalized)}
    if len(compounds) < 2:
        raise TyreStrategyBindingError(f"{gp}: {driver} must use at least two slick compounds")
    normalized.sort(key=lambda stop: stop["lap"])
    return {"starting_compound": start, "pit_stops": normalized}


def validate_driver_tyre_strategy_v284(
    gp: str, driver: str, raw: Any, race_laps: int
) -> dict[str, Any]:
    """Public validation entry point for one explicit dry-race driver strategy."""
    if gp not in OFFICIAL_GPS:
        raise TyreStrategyBindingError(f"Unknown official Grand Prix: {gp}")
    if not isinstance(driver, str) or not driver.strip():
        raise TyreStrategyBindingError("Driver name must be explicit")
    if type(race_laps) is not int or race_laps < 3:
        raise TyreStrategyBindingError(f"{gp}: race_laps must be an integer of at least 3")
    return _validate_driver_strategy(gp, driver, raw, race_laps)


def bind_tyre_strategies_v284(
    payload: Any,
    player_team: str,
    player_strategies_by_gp: Mapping[str, Any],
    opponent_strategy_provider: StrategyProvider,
    *,
    seed: int = 20261228,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Bind 18 explicit driver strategies per GP, then build the V117 season.

    The provider is called once for each of the five rival teams at each GP.
    It receives only the GP, team, that team's driver names, race-lap count and
    technical seed. It is not given hidden setup targets or driver optima.
    """
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise TyreStrategyBindingError("V284 requires a V117 schema_version=1 payload")
    if player_team not in OFFICIAL_TEAMS:
        raise TyreStrategyBindingError("V284 player_team must be one of the six official teams")
    if not callable(opponent_strategy_provider):
        raise TyreStrategyBindingError("V284 requires an explicit opponent AI strategy provider")
    if type(seed) is not int:
        raise TyreStrategyBindingError("V284 seed must be an integer")
    if not isinstance(player_strategies_by_gp, Mapping) or set(player_strategies_by_gp) != set(OFFICIAL_GPS):
        raise TyreStrategyBindingError("V284 requires explicit player strategies for all 18 Grand Prix")

    roster = load_official_roster_v114()
    drivers_by_team = {
        team: tuple(row["driver"] for row in roster if row["team"] == team)
        for team in OFFICIAL_TEAMS
    }
    if any(len(names) != 3 for names in drivers_by_team.values()):
        raise TyreStrategyBindingError("V284 requires exactly three official drivers per team")

    rounds = payload.get("rounds")
    if not isinstance(rounds, list) or len(rounds) != 18:
        raise TyreStrategyBindingError("V284 requires the exact 18-round V117 calendar")
    normalized_rounds = []
    decision_count = 0
    ai_team_calls = 0
    for gp, original_round in zip(OFFICIAL_GPS, rounds):
        if not isinstance(original_round, dict) or original_round.get("gp") != gp:
            raise TyreStrategyBindingError(f"V284 round order mismatch; expected {gp}")
        if original_round.get("pit_plans") not in (None, []):
            raise TyreStrategyBindingError(f"{gp}: V284 will not silently overwrite existing pit plans")
        race_laps = original_round.get("race_laps")
        if race_laps is None:
            race_laps = get_official_race_distance_v272(gp)["race_laps"]
        if type(race_laps) is not int or race_laps < 3:
            raise TyreStrategyBindingError(f"{gp}: V284 requires a valid sourced race-lap count")

        choices: dict[str, dict[str, Any]] = {}
        player_rows = player_strategies_by_gp[gp]
        if not isinstance(player_rows, Mapping) or set(player_rows) != set(drivers_by_team[player_team]):
            raise TyreStrategyBindingError(f"{gp}: player must decide for exactly the three drivers of {player_team}")
        for driver, raw in player_rows.items():
            choices[driver] = _validate_driver_strategy(gp, driver, raw, race_laps)
            decision_count += 1

        for team in OFFICIAL_TEAMS:
            if team == player_team:
                continue
            names = drivers_by_team[team]
            ai_rows = opponent_strategy_provider(gp, team, names, race_laps, seed)
            if not isinstance(ai_rows, Mapping) or set(ai_rows) != set(names):
                raise TyreStrategyBindingError(f"{gp}: AI policy for {team} must decide for exactly its three drivers")
            for driver, raw in ai_rows.items():
                choices[driver] = _validate_driver_strategy(gp, driver, raw, race_laps)
                decision_count += 1
            ai_team_calls += 1

        if set(choices) != {row["driver"] for row in roster} or len(choices) != 18:
            raise TyreStrategyBindingError(f"{gp}: strategy coverage must contain all 18 official drivers")
        row = deepcopy(original_round)
        row["starting_compounds"] = {
            driver: strategy["starting_compound"] for driver, strategy in choices.items()
        }
        row["pit_plans"] = [
            {"driver": driver, "lap": stop["lap"], "compound": stop["compound"]}
            for driver, strategy in choices.items()
            for stop in strategy["pit_stops"]
        ]
        normalized_rounds.append(row)

    bound_payload = deepcopy(payload)
    bound_payload["rounds"] = normalized_rounds
    plans = build_season_plans_v117(bound_payload)
    return plans, {
        "version": VERSION,
        "grand_prix_count": len(plans),
        "driver_decisions": decision_count,
        "player_driver_decisions": 18 * 3,
        "opponent_team_policy_calls": ai_team_calls,
        "opponent_driver_decisions": 18 * 15,
        "all_18_drivers_decide_each_gp": True,
        "per_gp_starting_compounds": True,
        "pit_plans_come_from_explicit_decisions": True,
        "inventory_rule": "6 slick sets total; 2 reserved for practice; maximum 4 race sets",
        "two_slick_compounds_enforced_by_v94": True,
        "weather_and_pit_lane_loss_are_not_fabricated": True,
        "ai_policy_receives_hidden_optima": False,
    }


__all__ = [
    "VERSION", "TyreStrategyBindingError", "validate_driver_tyre_strategy_v284", "bind_tyre_strategies_v284",
]
