"""V257 — bind five non-cheating rival teams into the real V119/V103 season path.

Rivals use only public circuit geometry, public driver attributes and the same
three-session information-width rules available to the human player. The human
team's eight controls are supplied explicitly. V253 resolves hidden targets
only after all 18 drivers have made their choices; the AI never receives those
targets or per-parameter deviations.
"""
from __future__ import annotations

from typing import Any, Mapping

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V117.f1_season_plan_builder_v117 import build_season_plans_v117
from V253.live_season_setup_penalty_v253 import (
    LiveSeasonSetupError, prepare_season_plans_v253,
)
from V254.ai_free_practice_agent_v254 import build_opponent_practice_plan_v254

VERSION = "V257"
PARAMETER_ORDER = (
    "front_wing", "rear_wing", "ride_height", "engine_race_mode",
    "engine_qualifying_mode", "suspension", "brake_balance", "differential",
)


class OpponentSeasonBindingError(ValueError):
    """Invalid or unfair opponent-season input."""


def prepare_opponent_ai_season_v257(
    payload: Any,
    *,
    root: str | None = None,
) -> tuple[tuple, dict[str, Any]]:
    """Build the real 18-round season with five rival AI teams and human inputs.

    Required additions to the V117 payload:
      player_team: one of the six validated teams
      player_setups_by_gp: every GP -> exactly the three human-team drivers ->
                           all eight explicit integer setup values 0..100
      opponent_ai_seed: optional deterministic integer seed
    All rounds remain dry-only until the approved intermediate/wet tyre physics
    is implemented. No defaults are fabricated for the human's setup choices.
    """
    if not isinstance(payload, dict):
        raise OpponentSeasonBindingError("Season payload must be an object")
    player_team = payload.get("player_team")
    if player_team not in OFFICIAL_TEAMS:
        raise OpponentSeasonBindingError("Choose one of the six official player teams")
    seed = payload.get("opponent_ai_seed", 20261226)
    if type(seed) is not int:
        raise OpponentSeasonBindingError("Opponent AI seed must be an integer")

    plans = build_season_plans_v117(payload)
    player_drivers = {
        car.profile.driver for car in plans[0].cars if car.profile.team == player_team
    }
    if len(player_drivers) != 3:
        raise OpponentSeasonBindingError("The human team must contain exactly three drivers")

    player_setups = payload.get("player_setups_by_gp")
    if not isinstance(player_setups, Mapping) or set(player_setups) != set(OFFICIAL_GPS):
        raise OpponentSeasonBindingError(
            "The human team must supply its eight setup values for all 18 Grand Prix"
        )

    selected_setups_by_gp: dict[str, dict[str, dict[str, int]]] = {}
    practice_summaries = []
    for gp in OFFICIAL_GPS:
        human_round = player_setups[gp]
        if not isinstance(human_round, Mapping) or set(human_round) != player_drivers:
            raise OpponentSeasonBindingError(
                f"{gp}: provide setup choices for exactly the three drivers of {player_team}"
            )
        merged: dict[str, dict[str, int]] = {}
        for driver, setup in human_round.items():
            if not isinstance(setup, Mapping) or set(setup) != set(PARAMETER_ORDER):
                raise OpponentSeasonBindingError(
                    f"{gp}: {driver} must provide exactly the eight official setup controls"
                )
            checked = {}
            for parameter in PARAMETER_ORDER:
                value = setup[parameter]
                if type(value) is not int or not 0 <= value <= 100:
                    raise OpponentSeasonBindingError(
                        f"{gp}: {driver} {parameter} must be an integer from 0 to 100"
                    )
                checked[parameter] = value
            merged[driver] = checked

        ai = build_opponent_practice_plan_v254(
            gp, player_team, season=2027, seed=seed,
        )
        rival_count = 0
        for team in ai["teams"]:
            for driver in team["drivers"]:
                if driver["hidden_optima_read"] is not False:
                    raise OpponentSeasonBindingError("Opponent AI attempted hidden-optimum access")
                if len(driver["sessions"]) != 3:
                    raise OpponentSeasonBindingError("Every rival must choose exactly three sessions")
                if set(driver["selected_setup"]) != set(PARAMETER_ORDER):
                    raise OpponentSeasonBindingError("Every rival must choose all eight setup values")
                merged[driver["driver"]] = dict(driver["selected_setup"])
                rival_count += 1
        if rival_count != 15 or len(merged) != 18:
            raise OpponentSeasonBindingError(f"{gp}: all 15 rivals and 3 human drivers are required")
        selected_setups_by_gp[gp] = merged
        practice_summaries.append({
            "gp": gp,
            "rival_team_count": ai["opponent_team_count"],
            "rival_driver_count": ai["opponent_driver_count"],
            "sessions_per_rival": ai["practice_sessions_per_driver"],
            "rival_decisions": [
                {
                    "team": team["team"],
                    "drivers": [
                        {
                            "driver": driver["driver"],
                            "sessions": [item["program"] for item in driver["sessions"]],
                            "teammate_feedback_parameters": list(driver["teammate_feedback_parameters"]),
                            "selected_setup": dict(driver["selected_setup"]),
                        }
                        for driver in team["drivers"]
                    ],
                }
                for team in ai["teams"]
            ],
            "hidden_optima_read": False,
        })

    # Existing V253 resolver is applied only after both human and AI choices
    # are complete. It validates the same approved snapshots for all 18 drivers.
    try:
        prepared = prepare_season_plans_v253(
            plans, selected_setups_by_gp,
            season=2027,
            weather_by_gp={gp: "DRY" for gp in OFFICIAL_GPS},
            root=root,
        )
    except LiveSeasonSetupError as error:
        raise OpponentSeasonBindingError(str(error)) from error

    return prepared, {
        "version": VERSION,
        "player_team": player_team,
        "grand_prix_count": len(prepared),
        "rival_team_count": 5,
        "rival_driver_count": 15,
        "human_driver_count": 3,
        "sessions_per_rival": 3,
        "setups_per_driver": 8,
        "all_18_drivers_have_approved_race_setup_penalty": True,
        "hidden_optima_exposed": False,
        "rivals_use_same_information_policy_as_human": True,
        "wet_rounds_enabled": False,
        "practice_by_gp": practice_summaries,
    }


__all__ = [
    "VERSION", "OpponentSeasonBindingError", "prepare_opponent_ai_season_v257",
]
