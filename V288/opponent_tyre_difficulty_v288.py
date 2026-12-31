"""V288 — player-roster-adaptive difficulty wrapper for the rival tyre policy.

Difficulty is adapted only from public V53 player-team attributes. The rival
policy still receives only its own drivers, GP, official race laps and seed.
No player setup, race result, hidden optimum, weather or degradation is read.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS, load_official_roster_v114
from V287.opponent_tyre_strategy_policy_v287 import (
    build_opponent_tyre_strategies_v287,
)

VERSION = "V288"
DIFFICULTIES = ("easy", "normal", "hard", "adaptive")
PLAYER_TEAM_ATTRIBUTES = (
    "tyre_management", "tactics", "risk", "dry",
    "overtaking", "defense", "qualifying",
)


class OpponentDifficultyError(ValueError):
    """Invalid player team or opponent AI difficulty setting."""


def resolve_opponent_ai_difficulty_v288(
    player_team: str, requested: str = "adaptive"
) -> dict[str, Any]:
    """Resolve adaptive difficulty from the selected team's public roster only."""
    if player_team not in OFFICIAL_TEAMS:
        raise OpponentDifficultyError("V288 requires one of the six official player teams")
    if requested not in DIFFICULTIES:
        raise OpponentDifficultyError(
            "opponent_ai_difficulty must be easy, normal, hard or adaptive"
        )
    roster = load_official_roster_v114()
    players = [row for row in roster if row["team"] == player_team]
    if len(players) != 3:
        raise OpponentDifficultyError("V288 requires exactly three official player-team drivers")
    average = sum(
        int(row[attribute])
        for row in players
        for attribute in PLAYER_TEAM_ATTRIBUTES
    ) / (len(players) * len(PLAYER_TEAM_ATTRIBUTES))
    if requested == "adaptive":
        resolved = "hard" if average >= 85 else "normal" if average >= 75 else "easy"
    else:
        resolved = requested
    return {
        "version": VERSION,
        "requested": requested,
        "resolved": resolved,
        "player_team_public_average": round(average, 2),
        "adaptation_source": "V53 public player-team attributes only",
        "thresholds": {"easy_below": 75, "normal_from": 75, "hard_from": 85},
        "hidden_player_setup_or_race_data_read": False,
    }


def build_opponent_tyre_strategy_provider_v288(
    player_team: str, requested_difficulty: str = "adaptive"
) -> tuple[Callable, dict[str, Any]]:
    """Return a V284-compatible provider and its explicit difficulty report."""
    report = resolve_opponent_ai_difficulty_v288(player_team, requested_difficulty)
    resolved = report["resolved"]
    shift = {"easy": -0.025, "normal": 0.0, "hard": 0.025}[resolved]

    def provider(
        gp: str, team: str, drivers: tuple[str, ...], race_laps: int, seed: int
    ) -> Mapping[str, Any]:
        choices = build_opponent_tyre_strategies_v287(
            gp, team, drivers, race_laps, seed
        )
        adjusted = {}
        for driver, raw in choices.items():
            row = {
                "starting_compound": raw["starting_compound"],
                "pit_stops": [dict(stop) for stop in raw["pit_stops"]],
            }
            stops = row["pit_stops"]
            if stops and shift:
                # A bounded decision-quality adjustment, not a wear threshold:
                # stronger difficulty tends to delay the chosen stop window.
                for stop in stops:
                    stop["lap"] = min(
                        race_laps - 1,
                        max(1, round(stop["lap"] + race_laps * shift)),
                    )
                for index in range(1, len(stops)):
                    stops[index]["lap"] = max(
                        stops[index]["lap"], stops[index - 1]["lap"] + 1
                    )
                if stops[-1]["lap"] >= race_laps:
                    stops[-1]["lap"] = race_laps - 1
                for index in range(len(stops) - 2, -1, -1):
                    stops[index]["lap"] = min(
                        stops[index]["lap"], stops[index + 1]["lap"] - 1
                    )
                for stop in stops:
                    stop["lap"] = max(1, stop["lap"])
            adjusted[driver] = row
        return adjusted

    return provider, report


__all__ = [
    "VERSION", "DIFFICULTIES", "OpponentDifficultyError",
    "resolve_opponent_ai_difficulty_v288",
    "build_opponent_tyre_strategy_provider_v288",
]
