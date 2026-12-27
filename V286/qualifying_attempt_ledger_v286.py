"""V286 — observed qualifying attempts and deterministic best-lap table.

This module consumes completed sector/lap timings. It does not simulate laps,
apply driver ratings, invent missing attempts, or define elimination rules.
Q1/Q2 rating effects are owned by V284/V285 upstream.
"""
from __future__ import annotations

import math
from typing import Any, Iterable

VERSION = "V286"
SESSIONS = ("Q1", "Q2", "Q3")
SECTOR_COUNT = 3
LAP_RECONCILIATION_TOLERANCE_S = 0.002


def _positive_finite(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"V286 {label} must be a finite positive number")
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise ValueError(f"V286 {label} must be a finite positive number")
    return number


def build_qualifying_timing_table_v286(
    session: str,
    expected_driver_ids: Iterable[str],
    observed_attempts: Iterable[dict[str, Any]],
) -> dict[str, Any]:
    """Rank each driver's fastest observed lap; drivers without a lap remain unranked.

    The caller supplies the roster and observed attempts. Equal lap times use
    driver_id only as a stable display order; no sporting tie-break is inferred.
    """
    if session not in SESSIONS:
        raise ValueError(f"V286 unsupported qualifying session: {session!r}")
    roster = list(expected_driver_ids)
    if len(roster) != 18 or any(not isinstance(item, str) or not item.strip() for item in roster):
        raise ValueError("V286 requires the 18 explicit non-empty driver identifiers")
    if len(set(roster)) != len(roster):
        raise ValueError("V286 driver identifiers must be unique")

    best: dict[str, dict[str, Any]] = {}
    seen_attempt_ids: set[str] = set()
    for attempt in observed_attempts:
        if not isinstance(attempt, dict):
            raise ValueError("V286 each observed attempt must be a mapping")
        driver_id = attempt.get("driver_id")
        if driver_id not in roster:
            raise ValueError(f"V286 attempt references unknown driver: {driver_id!r}")
        attempt_id = attempt.get("attempt_id")
        if not isinstance(attempt_id, str) or not attempt_id.strip():
            raise ValueError("V286 attempt_id must be a non-empty string")
        if attempt_id in seen_attempt_ids:
            raise ValueError(f"V286 duplicate attempt_id: {attempt_id}")
        seen_attempt_ids.add(attempt_id)

        lap_time = _positive_finite(attempt.get("lap_time_s"), "lap_time_s")
        raw_sectors = attempt.get("sector_times_s")
        if not isinstance(raw_sectors, (list, tuple)) or len(raw_sectors) != SECTOR_COUNT:
            raise ValueError("V286 each attempt requires exactly three sector times")
        sectors = [_positive_finite(value, "sector time") for value in raw_sectors]
        if abs(math.fsum(sectors) - lap_time) > LAP_RECONCILIATION_TOLERANCE_S:
            raise ValueError("V286 sector times do not reconcile to the observed lap time")

        candidate = {
            "attempt_id": attempt_id,
            "driver_id": driver_id,
            "lap_time_s": round(lap_time, 9),
            "sector_times_s": [round(value, 9) for value in sectors],
            "cumulative_times_s": [
                round(sectors[0], 9),
                round(sectors[0] + sectors[1], 9),
                round(math.fsum(sectors), 9),
            ],
        }
        prior = best.get(driver_id)
        if prior is None or (candidate["lap_time_s"], candidate["attempt_id"]) < (
            prior["lap_time_s"], prior["attempt_id"]
        ):
            best[driver_id] = candidate

    ordered = sorted(best.values(), key=lambda row: (row["lap_time_s"], row["driver_id"]))
    rows = []
    for position, row in enumerate(ordered, start=1):
        rows.append({"position": position, **row})
    for driver_id in roster:
        if driver_id not in best:
            rows.append({
                "position": None, "attempt_id": None, "driver_id": driver_id,
                "lap_time_s": None, "sector_times_s": None, "cumulative_times_s": None,
            })
    return {
        "version": VERSION,
        "session": session,
        "observed_attempt_count": len(seen_attempt_ids),
        "classified_driver_count": len(best),
        "unclassified_driver_count": len(roster) - len(best),
        "classification_basis": "fastest_observed_lap_only",
        "equal_time_display_order": "driver_id; no sporting tie-break inferred",
        "elimination_rules_applied": False,
        "missing_attempts_invented": False,
        "drivers": rows,
    }


__all__ = ["VERSION", "SESSIONS", "LAP_RECONCILIATION_TOLERANCE_S",
           "build_qualifying_timing_table_v286"]
