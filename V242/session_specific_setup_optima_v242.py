"""V242 — resolve approved setup targets by GP, season, weather and session.

V238/V239/V240 remain immutable historical snapshots. This adapter does not
invent qualifying/race engine targets: both explicit records must exist.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from V237.setup_penalty_engine_v237 import (
    PARAMETER_ORDER,
    calculate_setup_penalty_v237,
)

VERSION = "V242"
SHARED_PARAMETERS = (
    "front_wing",
    "rear_wing",
    "ride_height",
    "suspension",
    "brake_balance",
    "differential",
)
SESSION_SPECIFIC_PARAMETERS = ("engine_race_mode", "engine_qualifying_mode")
VALID_SESSIONS = ("QUALIFYING", "RACE")
VALID_WEATHER = ("DRY", "WET", "SOAKED")
REQUIRED_FIELDS = {
    "gp", "season", "weather", "session", "parameter",
    "optimal_value", "status",
}


class OptimaResolutionError(ValueError):
    """Raised when an approved, unambiguous target set is unavailable."""


def _index_records(records: Iterable[Mapping[str, Any]], gp: str,
                   season: int, weather: str) -> dict[tuple[str, str], int]:
    indexed: dict[tuple[str, str], int] = {}
    for record in records:
        if not isinstance(record, Mapping) or not REQUIRED_FIELDS.issubset(record):
            raise OptimaResolutionError("Each target record must contain all required fields")
        if (record["gp"], record["season"], record["weather"]) != (gp, season, weather):
            continue
        if record["status"] != "APPROVED":
            raise OptimaResolutionError("Unapproved target records cannot be used")
        parameter, session, value = record["parameter"], record["session"], record["optimal_value"]
        if parameter not in PARAMETER_ORDER:
            raise OptimaResolutionError(f"Unknown setup parameter: {parameter}")
        if session not in ("ALL_SESSIONS", *VALID_SESSIONS):
            raise OptimaResolutionError(f"Unknown target session: {session}")
        if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 100:
            raise OptimaResolutionError("Optimal values must be integer points from 0 to 100")
        key = (parameter, session)
        if key in indexed:
            raise OptimaResolutionError(f"Duplicate target record: {key}")
        indexed[key] = value
    return indexed


def _resolve_hidden_optima_v242(records: Iterable[Mapping[str, Any]], *,
                                gp: str, season: int, weather: str,
                                session: str) -> dict[str, int]:
    """Internal resolver. Never return this mapping from a player-facing API."""
    if session not in VALID_SESSIONS:
        raise OptimaResolutionError("session must be QUALIFYING or RACE")
    if weather not in VALID_WEATHER:
        raise OptimaResolutionError("weather must be DRY, WET or SOAKED")
    indexed = _index_records(records, gp, season, weather)
    resolved: dict[str, int] = {}
    for parameter in SHARED_PARAMETERS:
        key = (parameter, "ALL_SESSIONS")
        if key not in indexed:
            raise OptimaResolutionError(f"Missing shared target: {parameter}")
        resolved[parameter] = indexed[key]
    for parameter in SESSION_SPECIFIC_PARAMETERS:
        key = (parameter, session)
        if key not in indexed:
            raise OptimaResolutionError(
                f"Missing explicit {session} target for {parameter}; no fallback is allowed"
            )
        resolved[parameter] = indexed[key]
    if set(resolved) != set(PARAMETER_ORDER):
        raise OptimaResolutionError("Resolved target set does not match the eight official parameters")
    return resolved


def calculate_setup_penalty_v242(selected_setup: Mapping[str, Any],
                                 records: Iterable[Mapping[str, Any]], *,
                                 gp: str, season: int, weather: str,
                                 session: str) -> dict[str, Any]:
    """Resolve hidden targets and return only the V237 penalty result."""
    targets = _resolve_hidden_optima_v242(
        records, gp=gp, season=season, weather=weather, session=session
    )
    result = calculate_setup_penalty_v237(selected_setup, targets, session)
    return {
        "version": VERSION,
        "session": session,
        "weather": weather,
        "total_penalty_seconds_per_lap": result["total_penalty_seconds_per_lap"],
        "hidden_optima_exposed": False,
        "parameter_breakdown_exposed": False,
    }


__all__ = [
    "VERSION", "SHARED_PARAMETERS", "SESSION_SPECIFIC_PARAMETERS",
    "VALID_SESSIONS", "VALID_WEATHER", "OptimaResolutionError",
    "calculate_setup_penalty_v242",
]
