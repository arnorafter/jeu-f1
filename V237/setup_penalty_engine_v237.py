"""V237 — exact, hidden-target setup penalty calculation.

The module implements only the validated linear penalty rule. The caller must
resolve the correct hidden optimum set for the selected GP, season, weather
and session; this module never guesses or publishes target values.
"""
from __future__ import annotations

from decimal import Decimal
from typing import Any, Mapping

VERSION = "V237"
PENALTY_SECONDS_PER_POINT = Decimal("0.00526316")
PARAMETER_ORDER = (
    "front_wing",
    "rear_wing",
    "ride_height",
    "engine_race_mode",
    "engine_qualifying_mode",
    "suspension",
    "brake_balance",
    "differential",
)
VALID_SESSIONS = ("QUALIFYING", "RACE")


def _validate_values(values: Any, label: str) -> dict[str, int]:
    if not isinstance(values, Mapping):
        raise ValueError(f"{label} must be a mapping of the eight setup parameters")
    if set(values) != set(PARAMETER_ORDER):
        raise ValueError(f"{label} must contain exactly the eight official setup parameters")
    normalized: dict[str, int] = {}
    for parameter in PARAMETER_ORDER:
        value = values[parameter]
        if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 100:
            raise ValueError(f"{label}.{parameter} must be an integer from 0 to 100")
        normalized[parameter] = value
    return normalized


def calculate_setup_penalty_v237(
    selected_setup: Mapping[str, Any],
    hidden_optima: Mapping[str, Any],
    session: str,
) -> dict[str, Any]:
    """Calculate the approved total penalty without returning hidden targets.

    The caller is responsible for supplying the session-specific optimum set.
    No optimum, per-parameter deviation, or target-derived hint is returned.
    """
    if session not in VALID_SESSIONS:
        raise ValueError("session must be QUALIFYING or RACE")
    chosen = _validate_values(selected_setup, "selected_setup")
    targets = _validate_values(hidden_optima, "hidden_optima")
    total_deviation = sum(abs(chosen[key] - targets[key]) for key in PARAMETER_ORDER)
    total_penalty = PENALTY_SECONDS_PER_POINT * total_deviation
    return {
        "version": VERSION,
        "session": session,
        "coefficient_seconds_per_point_per_lap": float(PENALTY_SECONDS_PER_POINT),
        "total_deviation_points_internal": total_deviation,
        "total_penalty_seconds_per_lap": float(total_penalty),
        "hidden_optima_exposed": False,
        "parameter_breakdown_exposed": False,
    }


__all__ = [
    "VERSION",
    "PENALTY_SECONDS_PER_POINT",
    "PARAMETER_ORDER",
    "VALID_SESSIONS",
    "calculate_setup_penalty_v237",
]
