"""V237 — consume approved setup optima without exposing their values.

V237 is deliberately an isolated calculation contract. Provisional V229 setup
recommendations are not accepted as optima. Every target must be explicitly
approved and traceable to a source before a lap-time penalty can be computed.
"""
from __future__ import annotations

import math
from typing import Any

VERSION = "V237"
PENALTY_SECONDS_PER_POINT = 0.00526316
APPROVED_STATUS = "APPROVED"
REQUIRED_TARGET_FIELDS = {
    "gp", "session", "parameter", "optimal_value", "unit",
    "status", "source", "source_date",
}


def _nonempty_string(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value.strip()


def _finite_number(value: Any, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a finite number")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{field} must be a finite number")
    return number


def calculate_setup_penalty_v237(
    *, gp: str, session: str, parameter: str, actual_value: float,
    approved_target: dict[str, Any],
) -> dict[str, Any]:
    """Return a penalty, never the hidden target itself.

    The caller must provide a target whose GP, session and parameter exactly
    match the current context and whose approval/provenance fields are present.
    """
    gp = _nonempty_string(gp, "gp")
    session = _nonempty_string(session, "session")
    parameter = _nonempty_string(parameter, "parameter")
    if not isinstance(approved_target, dict):
        raise ValueError("approved_target must be an evidence object")
    missing = sorted(REQUIRED_TARGET_FIELDS - approved_target.keys())
    if missing:
        raise ValueError(f"approved target missing fields: {', '.join(missing)}")
    if approved_target["status"] != APPROVED_STATUS:
        raise ValueError("setup target is not approved")
    for field, expected in (("gp", gp), ("session", session), ("parameter", parameter)):
        if approved_target[field] != expected:
            raise ValueError(f"approved target {field} does not match calculation context")
    _nonempty_string(approved_target["unit"], "unit")
    _nonempty_string(approved_target["source"], "source")
    _nonempty_string(approved_target["source_date"], "source_date")

    target_value = _finite_number(approved_target["optimal_value"], "optimal_value")
    actual = _finite_number(actual_value, "actual_value")
    deviation_points = abs(actual - target_value)
    penalty = deviation_points * PENALTY_SECONDS_PER_POINT
    return {
        "version": VERSION,
        "gp": gp,
        "session": session,
        "parameter": parameter,
        "actual_value": actual,
        "unit": approved_target["unit"],
        "deviation_points": deviation_points,
        "penalty_seconds": penalty,
        "penalty_seconds_per_point": PENALTY_SECONDS_PER_POINT,
        "target_status": APPROVED_STATUS,
        "target_source": approved_target["source"],
        "target_source_date": approved_target["source_date"],
        "target_value_disclosed": False,
        "provisional_recommendations_used": False,
    }


def calculate_setup_penalties_v237(
    *, gp: str, session: str, actual_settings: dict[str, float],
    approved_targets: list[dict[str, Any]],
) -> dict[str, Any]:
    """Calculate only for explicitly supplied, unique, approved target rows."""
    if not isinstance(actual_settings, dict) or not actual_settings:
        raise ValueError("actual_settings must be a non-empty mapping")
    if not isinstance(approved_targets, list):
        raise ValueError("approved_targets must be a list")
    indexed: dict[str, dict[str, Any]] = {}
    for target in approved_targets:
        if not isinstance(target, dict):
            raise ValueError("each approved target must be an evidence object")
        key = target.get("parameter")
        if not isinstance(key, str) or not key:
            raise ValueError("each target requires a parameter")
        if key in indexed:
            raise ValueError(f"duplicate approved target for {key}")
        indexed[key] = target
    unknown = sorted(set(actual_settings) - set(indexed))
    if unknown:
        raise ValueError(f"no approved target supplied for: {', '.join(unknown)}")
    rows = [
        calculate_setup_penalty_v237(
            gp=gp, session=session, parameter=parameter,
            actual_value=value, approved_target=indexed[parameter],
        )
        for parameter, value in actual_settings.items()
    ]
    return {
        "version": VERSION,
        "gp": gp,
        "session": session,
        "parameter_count": len(rows),
        "total_penalty_seconds": sum(row["penalty_seconds"] for row in rows),
        "results": rows,
        "target_values_disclosed": False,
    }


__all__ = [
    "PENALTY_SECONDS_PER_POINT",
    "calculate_setup_penalty_v237",
    "calculate_setup_penalties_v237",
]
