"""V233 — complete official 18-round season gate.

This layer prevents a season from silently omitting, duplicating, or reordering
one of the 18 circuits already approved for the game. It delegates race physics
and points unchanged to V97.
"""
from __future__ import annotations

from typing import Sequence

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V97.f1_season_runner_v97 import GrandPrixPlanV97, SeasonResultV97, run_season_v97


def validate_complete_calendar_v233(rounds: Sequence[GrandPrixPlanV97]) -> tuple[GrandPrixPlanV97, ...]:
    """Require exactly the 18 approved Grand Prix, in their official order."""
    plans = tuple(rounds)
    supplied = tuple(plan.gp for plan in plans)
    if supplied != OFFICIAL_GPS:
        missing = tuple(gp for gp in OFFICIAL_GPS if gp not in supplied)
        unexpected = tuple(gp for gp in supplied if gp not in OFFICIAL_GPS)
        duplicates = tuple(gp for index, gp in enumerate(supplied) if gp in supplied[:index])
        raise ValueError(
            "V233 season must contain all 18 official Grand Prix in calendar order; "
            f"missing={missing}, unexpected={unexpected}, duplicates={duplicates}, "
            f"received_count={len(supplied)}"
        )
    return plans


def run_complete_season_v233(rounds: Sequence[GrandPrixPlanV97]) -> SeasonResultV97:
    """Run the full approved 18-GP season through the existing V97 engine."""
    plans = validate_complete_calendar_v233(rounds)
    return run_season_v97(plans)


__all__ = ["validate_complete_calendar_v233", "run_complete_season_v233"]
