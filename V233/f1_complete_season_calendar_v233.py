"""V233 — complete official 18-round season gate.

Calendar validation is intentionally independent from the legacy race-engine
imports. This lets the calendar safety check run even when old engine modules
are not packaged as importable Python modules in the repository.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Sequence

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS

if TYPE_CHECKING:
    from V97.f1_season_runner_v97 import GrandPrixPlanV97, SeasonResultV97


def validate_complete_calendar_v233(rounds: Sequence["GrandPrixPlanV97"]) -> tuple["GrandPrixPlanV97", ...]:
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


def run_complete_season_v233(rounds: Sequence["GrandPrixPlanV97"]) -> "SeasonResultV97":
    """Validate all 18 rounds, then delegate unchanged to the existing V97 engine."""
    plans = validate_complete_calendar_v233(rounds)
    # Lazy import: validating the calendar must not require loading the entire
    # historical race-engine dependency tree.
    from V97.f1_season_runner_v97 import run_season_v97
    return run_season_v97(plans)


__all__ = ["validate_complete_calendar_v233", "run_complete_season_v233"]
