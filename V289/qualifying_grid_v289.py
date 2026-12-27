"""V289 — validated Q1/Q2 classification and 18-car starting grid.

Consumes only observed attempts. Implements the already-approved format:
18 drivers in Q1, the fastest 9 advance to Q2, and Q2 sets grid positions 1–9.
The remaining Q1 drivers fill positions 10–18 in Q1 order. No synthetic lap,
tie-break, penalty, or additional sporting rule is introduced.
"""
from __future__ import annotations

from collections import Counter
from typing import Any, Iterable

from V286.qualifying_attempt_ledger_v286 import build_qualifying_timing_table_v286

VERSION = "V289"
Q1_ADVANCERS = 9
MAX_ATTEMPTS_PER_DRIVER_PER_SESSION = 2


def _validate_attempt_limits(session: str, attempts: list[dict[str, Any]], roster_ids: set[str]) -> None:
    counts = Counter()
    for attempt in attempts:
        if not isinstance(attempt, dict):
            raise ValueError(f"V289 {session} attempts must be objects")
        driver_id = attempt.get("driver_id")
        if not isinstance(driver_id, str) or driver_id not in roster_ids:
            raise ValueError(f"V289 {session} contains an unknown driver: {driver_id!r}")
        counts[driver_id] += 1
        if counts[driver_id] > MAX_ATTEMPTS_PER_DRIVER_PER_SESSION:
            raise ValueError(
                f"V289 {session} allows at most two observed attempts per driver"
            )


def _ranked_complete_session(
    session: str, roster_ids: list[str], attempts: list[dict[str, Any]],
    expected_driver_ids: set[str],
) -> list[dict[str, Any]]:
    _validate_attempt_limits(session, attempts, set(roster_ids))
    table = build_qualifying_timing_table_v286(session, roster_ids, attempts)
    if table["classified_driver_count"] != len(expected_driver_ids):
        raise ValueError(
            f"V289 {session} requires one or more observed laps from exactly "
            f"{len(expected_driver_ids)} drivers"
        )
    rows = [
        row for row in table["drivers"]
        if row["driver_id"] in expected_driver_ids and row["lap_time_s"] is not None
    ]
    if {row["driver_id"] for row in rows} != expected_driver_ids:
        raise ValueError(f"V289 {session} does not cover the required driver set")
    rows.sort(key=lambda row: row["lap_time_s"])
    lap_times = [row["lap_time_s"] for row in rows]
    if len(set(lap_times)) != len(lap_times):
        raise ValueError(
            f"V289 {session} has equal best lap times; no sporting tie-break is approved"
        )
    return rows


def build_qualifying_grid_v289(
    official_roster: Iterable[dict[str, Any]],
    q1_attempts: Iterable[dict[str, Any]],
    q2_attempts: Iterable[dict[str, Any]],
) -> dict[str, Any]:
    """Build the complete grid from observed Q1/Q2 times for the official 18 drivers."""
    roster = list(official_roster)
    if len(roster) != 18:
        raise ValueError("V289 requires the official 18-driver roster")
    if any(not isinstance(row, dict) for row in roster):
        raise ValueError("V289 roster rows must be objects")
    driver_ids = [row.get("driver") for row in roster]
    if any(not isinstance(name, str) or not name.strip() for name in driver_ids):
        raise ValueError("V289 roster requires 18 non-empty driver names")
    if len(set(driver_ids)) != 18:
        raise ValueError("V289 official driver names must be unique")
    team_by_driver = {row["driver"]: row.get("team") for row in roster}
    q1 = list(q1_attempts)
    q2 = list(q2_attempts)

    q1_rows = _ranked_complete_session("Q1", driver_ids, q1, set(driver_ids))
    q1_qualifiers = {row["driver_id"] for row in q1_rows[:Q1_ADVANCERS]}
    q1_non_qualifiers = {row["driver_id"] for row in q1_rows[Q1_ADVANCERS:]}
    q2_rows = _ranked_complete_session("Q2", driver_ids, q2, q1_qualifiers)
    q2_driver_ids = {row["driver_id"] for row in q2_rows}
    if q2_driver_ids != q1_qualifiers:
        raise ValueError("V289 Q2 must contain exactly the nine Q1 qualifiers")

    grid = []
    for position, row in enumerate(q2_rows, start=1):
        grid.append({
            "position": position, "driver": row["driver_id"],
            "team": team_by_driver[row["driver_id"]], "source_session": "Q2",
            "best_lap_time_s": row["lap_time_s"],
            "sector_times_s": row["sector_times_s"],
        })
    for position, row in enumerate(q1_rows[Q1_ADVANCERS:], start=Q1_ADVANCERS + 1):
        grid.append({
            "position": position, "driver": row["driver_id"],
            "team": team_by_driver[row["driver_id"]], "source_session": "Q1",
            "best_lap_time_s": row["lap_time_s"],
            "sector_times_s": row["sector_times_s"],
        })

    if len(grid) != 18 or [row["position"] for row in grid] != list(range(1, 19)):
        raise ValueError("V289 failed to produce a complete 18-car grid")
    return {
        "version": VERSION,
        "format": "Q1_18_to_9_then_Q2_9",
        "q1_driver_count": 18,
        "q1_qualified_count": 9,
        "q2_driver_count": 9,
        "grid_driver_count": len(grid),
        "grid": grid,
        "source_policy": "observed_attempts_only",
        "attempt_policy": "maximum_two_per_driver_per_session",
        "tie_policy": "reject_equal_best_lap_times_no_sporting_tie_break",
        "synthetic_times_generated": False,
    }


__all__ = ["VERSION", "Q1_ADVANCERS", "MAX_ATTEMPTS_PER_DRIVER_PER_SESSION",
           "build_qualifying_grid_v289"]
