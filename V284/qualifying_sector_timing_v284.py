"""V284 — qualifying driver effect and proportional three-sector timing.

The 0.200 s per 24 rating points effect is applied per lap in Q1 and Q2 only.
Sector allocation uses the supplied measured/base sector durations; this module
never invents sector boundaries or circuit-specific split proportions.
"""
from __future__ import annotations

import math
from typing import Any, Sequence

VERSION = "V284"
REFERENCE_NOTE = 75
SECONDS_PER_24_POINTS = 0.200
SECONDS_PER_POINT = SECONDS_PER_24_POINTS / 24.0
SECTOR_NAMES = ("S1", "S2", "S3")
QUALIFYING_SESSIONS = ("Q1", "Q2")
NON_QUALIFYING_SESSIONS = ("FP1", "FP2", "FP3", "Q3", "RACE")


def _validate_note(note: Any) -> int:
    if type(note) is not int or not 60 <= note <= 100:
        raise ValueError("V284 qualifying note must be an integer from 60 to 100")
    return note


def qualifying_lap_delta_v284(note: int) -> float:
    """Return seconds added to one qualifying lap; negative means faster."""
    note = _validate_note(note)
    return (REFERENCE_NOTE - note) * SECONDS_PER_POINT


def distribute_lap_delta_v284(
    base_sector_times_s: Sequence[float], lap_delta_s: float
) -> dict[str, Any]:
    """Allocate a lap delta across three sectors in proportion to their base times."""
    if not isinstance(base_sector_times_s, (list, tuple)) or len(base_sector_times_s) != 3:
        raise ValueError("V284 requires exactly three base sector times")
    times = tuple(base_sector_times_s)
    if any(isinstance(v, bool) or not isinstance(v, (int, float))
           or not math.isfinite(v) or v <= 0 for v in times):
        raise ValueError("V284 base sector times must be finite positive numbers")
    if isinstance(lap_delta_s, bool) or not isinstance(lap_delta_s, (int, float)) or not math.isfinite(lap_delta_s):
        raise ValueError("V284 lap delta must be finite")
    total = sum(times)
    deltas = tuple(float(lap_delta_s) * value / total for value in times)
    adjusted = tuple(value + delta for value, delta in zip(times, deltas))
    if any(value <= 0 for value in adjusted):
        raise ValueError("V284 adjusted sector time must remain positive")
    return {
        "sector_names": list(SECTOR_NAMES),
        "base_sector_times_s": [round(float(v), 9) for v in times],
        "sector_deltas_s": [round(v, 9) for v in deltas],
        "sector_times_s": [round(v, 9) for v in adjusted],
        "cumulative_times_s": [
            round(adjusted[0], 9),
            round(adjusted[0] + adjusted[1], 9),
            round(sum(adjusted), 9),
        ],
        "base_lap_time_s": round(total, 9),
        "lap_delta_s": round(float(lap_delta_s), 9),
        "lap_time_s": round(sum(adjusted), 9),
    }


def build_session_sector_timing_v284(
    session: str,
    base_sector_times_s: Sequence[float],
    qualifying_note: int | None = None,
) -> dict[str, Any]:
    """Build sector and cumulative splits; driver rating affects Q1/Q2 only."""
    if session not in QUALIFYING_SESSIONS + NON_QUALIFYING_SESSIONS:
        raise ValueError("V284 session must be FP1, FP2, FP3, Q1, Q2, Q3 or RACE")
    if session in QUALIFYING_SESSIONS:
        if qualifying_note is None:
            raise ValueError("V284 Q1/Q2 timing requires the driver's qualifying note")
        delta = qualifying_lap_delta_v284(qualifying_note)
    else:
        delta = 0.0
    result = distribute_lap_delta_v284(base_sector_times_s, delta)
    result.update({
        "version": VERSION,
        "session": session,
        "qualifying_note": qualifying_note,
        "qualifying_effect_applied": session in QUALIFYING_SESSIONS,
        "effect_scope": "Q1 and Q2 only; never free practice, Q3 or race",
        "sector_share_method": "proportional to supplied base sector durations",
    })
    return result


__all__ = [
    "VERSION", "REFERENCE_NOTE", "SECONDS_PER_24_POINTS", "SECONDS_PER_POINT",
    "SECTOR_NAMES", "qualifying_lap_delta_v284", "distribute_lap_delta_v284",
    "build_session_sector_timing_v284",
]
