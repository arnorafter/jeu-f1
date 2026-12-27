"""V262 — privacy-safe free-practice inputs and complete public classifications.

This is a data contract, not a lap-time simulator. It validates choices and
projects only the information the rival teams are allowed to observe.
"""
from __future__ import annotations

import math
from typing import Any

VERSION = "V262"
FUEL_PERCENTAGES = (10, 25, 50, 100)
PROGRAMMES = ("race", "qualifying")
TYRE_COMPOUNDS = ("soft", "medium", "hard", "intermediate", "wet")


class FreePracticeContractError(ValueError):
    """Invalid free-practice choice or classification."""


def validate_session_choices_v262(
    session: Any,
    programme: Any,
    fuel_percent: Any,
    tyre_compound: Any,
) -> dict[str, Any]:
    """Validate a single session's private choices and return normalized data."""
    if type(session) is not int or session not in (1, 2, 3):
        raise FreePracticeContractError("session must be 1, 2 or 3")
    if programme not in PROGRAMMES:
        raise FreePracticeContractError("programme must be race or qualifying")
    if type(fuel_percent) is not int or fuel_percent not in FUEL_PERCENTAGES:
        raise FreePracticeContractError("fuel_percent must be 10, 25, 50 or 100")
    if tyre_compound not in TYRE_COMPOUNDS:
        raise FreePracticeContractError("unknown tyre compound")
    return {
        "session": session,
        "programme": programme,
        "fuel_percent": fuel_percent,
        "tyre_compound": tyre_compound,
    }


def build_public_classification_v262(rows: Any) -> dict[str, Any]:
    """Return all 18 cars ordered by elapsed time without leaking private choices.

    Each input row requires driver_id, driver, team, tyre_compound and elapsed_s.
    elapsed_s=None represents a driver without a recorded time and is retained
    at the end of the complete classification.
    """
    if not isinstance(rows, (list, tuple)) or len(rows) != 18:
        raise FreePracticeContractError("classification must contain exactly 18 drivers")

    seen: set[str] = set()
    normalized = []
    for row in rows:
        if not isinstance(row, dict):
            raise FreePracticeContractError("classification rows must be objects")
        driver_id = row.get("driver_id")
        driver = row.get("driver")
        team = row.get("team")
        compound = row.get("tyre_compound")
        elapsed = row.get("elapsed_s")
        if not all(isinstance(value, str) and value.strip() for value in (driver_id, driver, team)):
            raise FreePracticeContractError("driver identity and team are required")
        if driver_id in seen:
            raise FreePracticeContractError("driver_id values must be unique")
        seen.add(driver_id)
        if compound not in TYRE_COMPOUNDS:
            raise FreePracticeContractError("every driver must have a visible valid tyre compound")
        if elapsed is not None and (
            isinstance(elapsed, bool)
            or not isinstance(elapsed, (int, float))
            or not math.isfinite(elapsed)
            or elapsed < 0
        ):
            raise FreePracticeContractError("elapsed_s must be a finite non-negative number or null")
        last_lap = row.get("last_lap_s")
        if last_lap is not None and (
            isinstance(last_lap, bool)
            or not isinstance(last_lap, (int, float))
            or not math.isfinite(last_lap)
            or last_lap < 0
        ):
            raise FreePracticeContractError("last_lap_s must be a finite non-negative number or null")
        normalized.append({
            "driver_id": driver_id,
            "driver": driver,
            "team": team,
            "tyre_compound": compound,
            "elapsed_s": elapsed,
            "last_lap_s": last_lap,
        })

    normalized.sort(key=lambda item: (
        item["elapsed_s"] is None,
        item["elapsed_s"] if item["elapsed_s"] is not None else math.inf,
        item["driver_id"],
    ))
    classification = []
    for position, row in enumerate(normalized, start=1):
        classification.append({
            "position": position,
            **row,
            "status": "timed" if row["elapsed_s"] is not None else "no_time",
        })

    return {
        "version": VERSION,
        "driver_count": 18,
        "classification": classification,
        "public_fields": ["position", "driver", "team", "elapsed_s", "last_lap_s", "tyre_compound", "status"],
        "private_fields": ["programme", "fuel_percent"],
        "complete_classification": True,
    }


__all__ = [
    "VERSION", "FUEL_PERCENTAGES", "PROGRAMMES", "TYRE_COMPOUNDS",
    "FreePracticeContractError", "validate_session_choices_v262",
    "build_public_classification_v262",
]
