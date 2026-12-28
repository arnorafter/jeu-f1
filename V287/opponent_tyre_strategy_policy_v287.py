"""V287 — deterministic, non-cheating baseline rival dry-tyre strategy policy.

This is a transparent decision heuristic, not a tyre-wear or lap-time model.
It uses only public V53 driver attributes, official V272 race distance and a
technical seed. It never reads hidden setup targets, tyre degradation,
weather forecasts, pit-loss coefficients or player decisions.
"""
from __future__ import annotations

import hashlib
import random
from collections.abc import Mapping
from typing import Any

from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS, load_official_roster_v114
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V284.tyre_strategy_binding_v284 import SLICK_COMPOUNDS

VERSION = "V287"


class OpponentTyrePolicyError(ValueError):
    """Invalid input to the baseline opponent dry-tyre policy."""


def _stable_seed(*parts: Any) -> int:
    raw = "|".join(str(part) for part in parts).encode("utf-8")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "big")


def _driver_rows() -> dict[str, dict[str, Any]]:
    rows = load_official_roster_v114()
    result = {row["driver"]: row for row in rows}
    if len(result) != 18:
        raise OpponentTyrePolicyError("V287 requires the exact 18-driver official roster")
    return result


def build_opponent_tyre_strategies_v287(
    gp: str,
    team: str,
    drivers: tuple[str, ...],
    race_laps: int,
    seed: int,
) -> dict[str, dict[str, Any]]:
    """Return one deterministic dry strategy for each named rival driver.

    Policy:
    - one stop for tyre-management ratings >= 85, otherwise two;
    - the first stint length is adjusted by tyre management and a small,
      deterministic judgement variation;
    - starting compound is selected from tyre management, tactics and seeded
      uncertainty; subsequent stops use different slick compounds;
    - all pit laps are decisions of this policy, not degradation thresholds.

    The one/two-stop thresholds and stint-length heuristic are a baseline AI
    behaviour pending calibration against race telemetry. They do not alter
    the physical tyre model or assert a validated wear coefficient.
    """
    if team not in OFFICIAL_TEAMS:
        raise OpponentTyrePolicyError("V287 team must be one of the six official teams")
    if type(race_laps) is not int or race_laps < 3:
        raise OpponentTyrePolicyError("V287 requires a valid sourced race-lap count")
    if type(seed) is not int:
        raise OpponentTyrePolicyError("V287 seed must be an integer")
    if not isinstance(drivers, tuple) or len(drivers) != 3 or len(set(drivers)) != 3:
        raise OpponentTyrePolicyError("V287 requires exactly three distinct team drivers")

    roster = _driver_rows()
    if any(name not in roster or roster[name]["team"] != team for name in drivers):
        raise OpponentTyrePolicyError("V287 driver names must match the selected official team")

    result: dict[str, dict[str, Any]] = {}
    for driver in drivers:
        profile = roster[driver]
        tyre_skill = int(profile["tyre_management"])
        tactics = int(profile["tactics"])
        risk = int(profile["risk"])
        rng = random.Random(_stable_seed(VERSION, gp, team, driver, seed))
        # Skilled tyre managers lean toward harder opening compounds; tactics
        # and risk add bounded, reproducible uncertainty to the engineer call.
        compound_score = (tyre_skill - 80) * 0.055 + (tactics - 80) * 0.025
        compound_score += rng.uniform(-0.9, 0.9) + (risk - 80) * 0.006
        starting_index = 0 if compound_score < -0.45 else 2 if compound_score > 0.45 else 1
        starting = SLICK_COMPOUNDS[starting_index]

        stop_count = 1 if tyre_skill >= 85 else 2
        base_fraction = 0.50 + (tyre_skill - 80) * 0.0015 + (tactics - 80) * 0.0007
        first_fraction = min(0.62, max(0.38, base_fraction + rng.uniform(-0.035, 0.035)))
        first_lap = min(race_laps - 1, max(1, round(race_laps * first_fraction)))
        laps = [first_lap]
        if stop_count == 2:
            second_fraction = min(0.84, max(first_fraction + 0.12, 0.70 + (risk - 80) * 0.0005 + rng.uniform(-0.025, 0.025)))
            second_lap = min(race_laps - 1, max(first_lap + 1, round(race_laps * second_fraction)))
            if second_lap >= race_laps:
                second_lap = race_laps - 1
            if second_lap <= first_lap:
                stop_count = 1
            else:
                laps.append(second_lap)

        available = [compound for compound in SLICK_COMPOUNDS if compound != starting]
        if len(laps) == 1:
            stop_compounds = [available[0] if tactics >= 80 else available[1]]
        else:
            stop_compounds = available
            if starting == "Medium":
                stop_compounds = ["Soft", "Hard"]
            elif starting == "Soft":
                stop_compounds = ["Medium", "Hard"]
            else:
                stop_compounds = ["Medium", "Soft"]

        result[driver] = {
            "starting_compound": starting,
            "pit_stops": [
                {"lap": lap, "compound": compound}
                for lap, compound in zip(laps, stop_compounds)
            ],
        }
    return result


def build_v287_provider_report() -> dict[str, Any]:
    """Describe the limits of the installed baseline policy."""
    return {
        "version": VERSION,
        "policy_status": "baseline_heuristic_pending_telemetry_calibration",
        "inputs": ["public V53 tyre_management, tactics and risk", "official V272 race laps", "technical seed"],
        "weather_used": False,
        "hidden_optima_read": False,
        "tyre_wear_or_degradation_model": False,
        "pit_lane_loss_model": False,
        "pit_laps_are_ai_decisions_not_wear_thresholds": True,
        "stop_count_rule": "one stop at tyre_management >= 85; otherwise two",
        "physical_coefficients_changed": False,
    }


__all__ = [
    "VERSION", "OpponentTyrePolicyError", "build_opponent_tyre_strategies_v287",
    "build_v287_provider_report",
]
