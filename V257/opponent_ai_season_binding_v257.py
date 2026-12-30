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


def _validate_human_setup_fiches_v257(
    player_setups: Any,
    engineer_ranges: Any,
    player_drivers: set[str],
) -> dict[str, dict[str, dict[str, int]]]:
    """Require 54 finalized human fiches and validate all 432 manual values."""
    if not isinstance(player_setups, Mapping) or set(player_setups) != set(OFFICIAL_GPS):
        raise OpponentSeasonBindingError(
            "The human team must supply its eight setup values for all 18 Grand Prix"
        )
    if not isinstance(engineer_ranges, Mapping) or set(engineer_ranges) != set(OFFICIAL_GPS):
        raise OpponentSeasonBindingError(
            "Final engineer ranges are required for all 54 human driver/GP fiches"
        )

    normalized: dict[str, dict[str, dict[str, int]]] = {}
    for gp in OFFICIAL_GPS:
        human_round = player_setups[gp]
        range_round = engineer_ranges[gp]
        if not isinstance(human_round, Mapping) or set(human_round) != player_drivers:
            raise OpponentSeasonBindingError(
                f"{gp}: provide setup choices for exactly the three drivers of the player team"
            )
        if not isinstance(range_round, Mapping) or set(range_round) != player_drivers:
            raise OpponentSeasonBindingError(
                f"{gp}: finalized engineer ranges are required for exactly the three player drivers"
            )
        normalized[gp] = {}
        for driver in sorted(player_drivers):
            setup = human_round[driver]
            fiche = range_round[driver]
            if not isinstance(setup, Mapping) or set(setup) != set(PARAMETER_ORDER):
                raise OpponentSeasonBindingError(
                    f"{gp}: {driver} must provide exactly the eight official setup controls"
                )
            if not isinstance(fiche, Mapping) or fiche.get("finalized") is not True:
                raise OpponentSeasonBindingError(
                    f"{gp}: {driver} engineer fiche must be finalized after EL1–EL3 and two teammate clues"
                )
            if fiche.get("gp") != gp or fiche.get("driver") != driver:
                raise OpponentSeasonBindingError(
                    f"{gp}: {driver} engineer fiche identity does not match its GP/driver"
                )
            bounds_by_parameter = fiche.get("parameters")
            if not isinstance(bounds_by_parameter, Mapping) or set(bounds_by_parameter) != set(PARAMETER_ORDER):
                raise OpponentSeasonBindingError(
                    f"{gp}: {driver} finalized fiche must contain exactly eight engineer ranges"
                )
            checked: dict[str, int] = {}
            for parameter in PARAMETER_ORDER:
                value = setup[parameter]
                bounds = bounds_by_parameter[parameter]
                if type(value) is not int or not 0 <= value <= 100:
                    raise OpponentSeasonBindingError(
                        f"{gp}: {driver} {parameter} must be an integer from 0 to 100"
                    )
                if not isinstance(bounds, Mapping):
                    raise OpponentSeasonBindingError(
                        f"{gp}: {driver} {parameter} engineer range is malformed"
                    )
                lower, upper = bounds.get("range_min"), bounds.get("range_max")
                if type(lower) is not int or type(upper) is not int or not 0 <= lower <= upper <= 100:
                    raise OpponentSeasonBindingError(
                        f"{gp}: {driver} {parameter} engineer range must be valid integer bounds from 0 to 100"
                    )
                if not lower <= value <= upper:
                    raise OpponentSeasonBindingError(
                        f"{gp}: {driver} {parameter} choice {value} is outside finalized engineer range {lower}–{upper}"
                    )
                checked[parameter] = value
            normalized[gp][driver] = checked
    return normalized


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
      engineer_setup_ranges_by_gp_driver: every GP/driver -> finalized V322 fiche
                           with matching identity and eight integer min/max bounds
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
    engineer_ranges = payload.get("engineer_setup_ranges_by_gp_driver")
    checked_human_setups = _validate_human_setup_fiches_v257(
        player_setups, engineer_ranges, player_drivers
    )

    selected_setups_by_gp: dict[str, dict[str, dict[str, int]]] = {}
    practice_summaries = []
    for gp in OFFICIAL_GPS:
        merged: dict[str, dict[str, int]] = dict(checked_human_setups[gp])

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
        "human_setup_fiche_count": 54,
        "human_setup_values_validated": 432,
        "human_engineer_ranges_validated": True,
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
