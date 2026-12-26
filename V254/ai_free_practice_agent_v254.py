"""V254 — human-like opponent free-practice choices without hidden-optimum access.

Each rival driver chooses three practice programmes and eight setup values from
public circuit geometry plus an imperfect engineer estimate. Driver setup skill
controls the spread of the estimate. No V238-V251 target file or resolver is
imported or read by this module.
"""
from __future__ import annotations

import hashlib
import random
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS, load_official_roster_v114
from V115.f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115
from V236.free_practice_planner_v236 import PROGRAMS, PARAMETER_ORDER, build_free_practice_report_v236

VERSION = "V254"
PARAMETER_ORDER = (
    "front_wing", "rear_wing", "ride_height", "engine_race_mode",
    "engine_qualifying_mode", "suspension", "brake_balance", "differential",
)
PROGRAM_LABELS = {
    "aerodynamics": "Aérodynamique",
    "mechanical_grip": "Grip mécanique",
    "braking": "Freinage",
    "speed_traction": "Vitesse et traction",
}


class AIFreePracticeError(ValueError):
    """Invalid input for the opponent practice decision model."""


def _clamp(value: float) -> int:
    return max(0, min(100, int(round(value))))


def _seed(*parts: Any) -> int:
    raw = "|".join(str(part) for part in parts).encode("utf-8")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "big")


def _geometry_baseline(g: dict[str, Any]) -> dict[str, int]:
    """Coarse engineer estimates; deliberately not the hidden V248 formula."""
    straight = float(g["straight_pct"])
    fast = float(g["fast_corner_pct"])
    medium = float(g["medium_corner_pct"])
    slow = float(g["slow_corner_pct"])
    return {
        "front_wing": _clamp(16 + .28 * fast + .16 * medium + .10 * slow),
        "rear_wing": _clamp(20 + .22 * fast + .20 * medium + .18 * slow),
        "ride_height": _clamp(18 + .42 * slow + .20 * medium - .08 * straight),
        "engine_race_mode": _clamp(12 + .62 * straight + .18 * fast),
        "engine_qualifying_mode": _clamp(18 + .52 * straight + .25 * fast),
        "suspension": _clamp(18 + .36 * fast + .28 * medium + .10 * slow),
        "brake_balance": _clamp(20 + .48 * slow + .22 * medium),
        "differential": _clamp(18 + .52 * slow + .16 * fast),
    }


def _programme_scores(g: dict[str, Any], tactics: int) -> dict[str, float]:
    straight = float(g["straight_pct"])
    fast = float(g["fast_corner_pct"])
    medium = float(g["medium_corner_pct"])
    slow = float(g["slow_corner_pct"])
    tactical_bias = (tactics - 80) * .04
    return {
        "aerodynamics": .55 * fast + .35 * medium + .10 * slow + tactical_bias,
        "mechanical_grip": .58 * slow + .42 * medium - tactical_bias * .25,
        "braking": .62 * slow + .23 * medium + .15 * straight,
        "speed_traction": .68 * straight + .32 * slow + tactical_bias * .5,
    }


def build_opponent_practice_plan_v254(
    gp: str,
    player_team: str,
    *,
    season: int = 2027,
    seed: int = 20261226,
) -> dict[str, Any]:
    """Create three sessions and a plausible imperfect setup for every rival driver."""
    if player_team not in OFFICIAL_TEAMS:
        raise AIFreePracticeError("The player's team must be one of the six official teams")
    if type(season) is not int or season < 2027:
        raise AIFreePracticeError("V254 requires a season from 2027 onward")
    if type(seed) is not int:
        raise AIFreePracticeError("V254 seed must be an integer")

    geometry_rows = load_simplified_circuit_geometry_v115()
    geometry_by_gp = {row["gp"]: row for row in geometry_rows}
    if gp not in geometry_by_gp:
        raise AIFreePracticeError(f"Unknown official Grand Prix: {gp}")
    geometry = geometry_by_gp[gp]
    roster = load_official_roster_v114()
    rivals = [row for row in roster if row["team"] != player_team]
    if len(rivals) != 15:
        raise AIFreePracticeError("V254 expected exactly 15 rival drivers across five teams")

    teams = []
    for team in OFFICIAL_TEAMS:
        if team == player_team:
            continue
        drivers = []
        for driver in (row for row in rivals if row["team"] == team):
            rng = random.Random(_seed(VERSION, season, gp, seed, driver["driver"]))
            setup_skill = int(driver["setup"])
            tactics = int(driver["tactics"])
            risk = int(driver["risk"])
            # Low setup skill permits large errors; elite setup skill can be precise.
            error_radius = max(4, min(42, round(42 - .78 * (setup_skill - 60))))
            scores = _programme_scores(geometry, tactics)
            choice_noise = max(1.0, (100 - setup_skill) * .22 + (risk - 80) * .04)
            sessions = []
            for index in range(3):
                adjusted = {
                    name: score + rng.uniform(-choice_noise, choice_noise)
                    for name, score in scores.items()
                }
                selected = max(adjusted, key=adjusted.get)
                sessions.append({
                    "session": index + 1,
                    "program": selected,
                    "label": PROGRAM_LABELS[selected],
                    "parameters": list(PROGRAMS[selected]),
                    "decision_basis": "circuit_geometry_and_driver_style_with_imperfect_engineer_judgement",
                })

            # The AI gets the same three-session information widths as the player.
            # It may request two teammate clues only from parameters not tested.
            preliminary = build_free_practice_report_v236([item["program"] for item in sessions])
            eligible = list(preliminary["teammate_eligible_parameters"])
            if len(eligible) < 2:
                # The AI plans the third programme so it keeps two parameters
                # available for the same teammate-feedback step as the player.
                first_two = [item["program"] for item in sessions[:2]]
                candidates = []
                for candidate in PROGRAMS:
                    trial = build_free_practice_report_v236(first_two + [candidate])
                    if len(trial["teammate_eligible_parameters"]) >= 2:
                        candidates.append(candidate)
                if not candidates:
                    raise AIFreePracticeError("No valid three-session plan leaves two teammate clues")
                adjusted = {
                    name: scores[name] + rng.uniform(-choice_noise, choice_noise)
                    for name in candidates
                }
                selected = max(adjusted, key=adjusted.get)
                sessions[2] = {
                    "session": 3,
                    "program": selected,
                    "label": PROGRAM_LABELS[selected],
                    "parameters": list(PROGRAMS[selected]),
                    "decision_basis": "public_geometry_and_imperfect_engineer_judgement_with_teammate_feedback_planning",
                }
                preliminary = build_free_practice_report_v236(
                    [item["program"] for item in sessions]
                )
                eligible = list(preliminary["teammate_eligible_parameters"])
            teammate_parameters = rng.sample(eligible, 2)
            report = build_free_practice_report_v236(
                [item["program"] for item in sessions], teammate_parameters
            )
            uncertainty = {row["key"]: row["information_width_points"] for row in report["parameters"]}
            baseline = _geometry_baseline(geometry)
            # More practice information narrows the engineer's estimate; driver
            # setup skill also matters. The AI never reads the actual optimum.
            per_parameter_error = {
                parameter: max(2, min(error_radius, int(round(width / 2))))
                for parameter, width in uncertainty.items()
            }
            setup_values = {
                parameter: _clamp(value + rng.randint(-per_parameter_error[parameter],
                                                       per_parameter_error[parameter]))
                for parameter, value in baseline.items()
            }
            drivers.append({
                "driver": driver["driver"],
                "team": team,
                "driver_setup_skill": setup_skill,
                "estimated_setup_error_radius_points": error_radius,
                "sessions": sessions,
                "teammate_feedback_parameters": teammate_parameters,
                "selected_setup": setup_values,
                "per_parameter_error_radius_points": per_parameter_error,
                "information_width_points": uncertainty,
                "human_like_variability": "deterministic_seeded_imperfect_estimate",
                "hidden_optima_read": False,
            })
        teams.append({"team": team, "drivers": drivers})

    return {
        "version": VERSION,
        "season": season,
        "gp": gp,
        "player_team": player_team,
        "opponent_team_count": len(teams),
        "opponent_driver_count": sum(len(team["drivers"]) for team in teams),
        "practice_sessions_per_driver": 3,
        "setup_scale": [0, 100],
        "teams": teams,
        "policy": (
            "Rival drivers choose three practice programmes and eight values from "
            "public circuit geometry and imperfect engineer estimates. Skill changes "
            "the error range. The same three-session information widths and two teammate clues "
            "as the player are used. Hidden setup optima are never read."
        ),
        "hidden_optima_exposed": False,
    }


__all__ = ["VERSION", "AIFreePracticeError", "build_opponent_practice_plan_v254"]
