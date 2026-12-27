"""V266 — session-level free-practice choices and public classification.

Private programme/fuel choices are validated separately from the public timing
classification. Tyre compound and elapsed times are public; fuel and programme
never enter the public projection.
"""
from __future__ import annotations

import math
from typing import Any

from V262.free_practice_contract_v262 import (
    FreePracticeContractError, build_public_classification_v262,
    validate_session_choices_v262,
)

VERSION = "V266"
FUEL_PERCENTAGES = (10, 25, 50, 100)
PROGRAMMES = ("race", "qualifying")
TECHNICAL_PROGRAMS = ("aerodynamics", "mechanical_grip", "braking", "speed_traction")
TYRE_COMPOUNDS = ("soft", "medium", "hard", "intermediate", "wet")


class FreePracticeSessionError(ValueError):
    """Invalid session choice or public classification."""


def validate_practice_sessions_v266(sessions: Any) -> dict[str, Any]:
    if not isinstance(sessions, (list, tuple)) or len(sessions) != 3:
        raise FreePracticeSessionError("exactly three free-practice sessions are required")
    normalized = []
    for expected, item in enumerate(sessions, start=1):
        if not isinstance(item, dict):
            raise FreePracticeSessionError("each session must be an object")
        session = item.get("session")
        programme = item.get("programme")
        fuel = item.get("fuel_percent")
        technical_program = item.get("technical_program")
        tyre = item.get("tyre_compound")
        if type(session) is not int or session != expected:
            raise FreePracticeSessionError("sessions must be numbered 1, 2 and 3 in order")
        if technical_program not in TECHNICAL_PROGRAMS:
            raise FreePracticeSessionError("unknown technical programme")
        try:
            choice = validate_session_choices_v262(session, programme, fuel, tyre)
        except FreePracticeContractError as error:
            raise FreePracticeSessionError(str(error)) from error
        normalized.append({**choice, "technical_program": technical_program})
    return {
        "version": VERSION,
        "session_count": 3,
        "sessions": normalized,
        "private_fields": ["programme", "technical_program", "fuel_percent"],
        "public_choice_fields": ["session", "tyre_compound"],
        "lap_time_effect": "V267_V40_V41_physical_simulation_with_V244_V251_setup_penalty_for_dry_slicks_on_16_anchored_circuits",
        "ready_for_timing_engine": True,
    }


def build_public_practice_classification_v266(rows: Any, session: Any) -> dict[str, Any]:
    if type(session) is not int or session not in (1, 2, 3):
        raise FreePracticeSessionError("session must be 1, 2 or 3")
    if not isinstance(rows, (list, tuple)) or len(rows) != 18:
        raise FreePracticeSessionError("classification must contain exactly 18 drivers")
    seen = set()
    normalized = []
    for row in rows:
        if not isinstance(row, dict):
            raise FreePracticeSessionError("classification rows must be objects")
        driver_id, driver, team = row.get("driver_id"), row.get("driver"), row.get("team")
        tyre, elapsed, last_lap = row.get("tyre_compound"), row.get("elapsed_s"), row.get("last_lap_s")
        if not all(isinstance(v, str) and v.strip() for v in (driver_id, driver, team)):
            raise FreePracticeSessionError("driver identity and team are required")
        if driver_id in seen:
            raise FreePracticeSessionError("driver_id values must be unique")
        seen.add(driver_id)
        if tyre not in TYRE_COMPOUNDS:
            raise FreePracticeSessionError("every driver must have a visible valid tyre compound")
        for value, name in ((elapsed, "elapsed_s"), (last_lap, "last_lap_s")):
            if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float))
                                      or not math.isfinite(value) or value < 0):
                raise FreePracticeSessionError(f"{name} must be a finite non-negative number or null")
        sector_times = row.get("sector_times_s")
        cumulative = row.get("sector_cumulative_times_s")
        if (sector_times is None) != (cumulative is None):
            raise FreePracticeSessionError("sector times and cumulative times must be supplied together")
        if sector_times is not None:
            if (not isinstance(sector_times, (list, tuple)) or len(sector_times) != 3
                    or not isinstance(cumulative, (list, tuple)) or len(cumulative) != 3):
                raise FreePracticeSessionError("sector timing must contain exactly three sectors")
            if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0
                   for v in list(sector_times) + list(cumulative)):
                raise FreePracticeSessionError("sector and cumulative times must be finite positive numbers")
            if elapsed is None or abs(sum(sector_times) - elapsed) > 0.002:
                raise FreePracticeSessionError("three sector times must reconcile to the best lap time")
            if (abs(cumulative[0] - sector_times[0]) > 0.002
                    or abs(cumulative[1] - sum(sector_times[:2])) > 0.002
                    or abs(cumulative[2] - sum(sector_times)) > 0.002):
                raise FreePracticeSessionError("cumulative sector times do not reconcile")
        normalized.append({
            "driver_id": driver_id, "driver": driver, "team": team,
            "tyre_compound": tyre, "elapsed_s": elapsed, "last_lap_s": last_lap,
            **({"sector_times_s": list(sector_times), "sector_cumulative_times_s": list(cumulative)}
               if sector_times is not None else {}),
        })
    public_rows = [{
        "driver_id": row["driver_id"], "driver": row["driver"], "team": row["team"],
        "tyre_compound": row["tyre_compound"], "elapsed_s": row["elapsed_s"],
        "last_lap_s": row["last_lap_s"],
    } for row in normalized]
    try:
        base_report = build_public_classification_v262(public_rows)
    except FreePracticeContractError as error:
        raise FreePracticeSessionError(str(error)) from error
    sector_by_driver = {
        row["driver_id"]: {
            key: row[key] for key in ("sector_times_s", "sector_cumulative_times_s")
            if key in row
        } for row in normalized
    }
    leader_time = next((row["elapsed_s"] for row in base_report["classification"]
                        if row["elapsed_s"] is not None), None)
    classification = []
    for row in base_report["classification"]:
        classification.append({
            **row,
            **sector_by_driver.get(row["driver_id"], {}),
            "gap_to_leader_s": (
                round(row["elapsed_s"] - leader_time, 3)
                if row["elapsed_s"] is not None and leader_time is not None else None
            ),
        })
    return {
        "version": VERSION, "session": session, "driver_count": 18,
        "classification": classification,
        "public_fields": base_report["public_fields"] + [
            "gap_to_leader_s", "sector_times_s", "sector_cumulative_times_s"
        ],
        "private_fields": ["programme", "technical_program", "fuel_percent"],
        "complete_classification": True,
    }


__all__ = [
    "VERSION", "FUEL_PERCENTAGES", "PROGRAMMES", "TECHNICAL_PROGRAMS", "TYRE_COMPOUNDS",
    "FreePracticeSessionError", "validate_practice_sessions_v266",
    "build_public_practice_classification_v266",
]
