"""V290 — Q1/Q2 grid with the earliest-achieved equal-time rule."""
from __future__ import annotations

import math
from collections import Counter
from typing import Any, Iterable

from V286.qualifying_attempt_ledger_v286 import build_qualifying_timing_table_v286
from V187.f1_starting_grid_v187 import build_starting_grid_v187

VERSION = "V290"
Q1_ADVANCERS = 9
MAX_ATTEMPTS_PER_DRIVER_PER_SESSION = 2


def _completed_at(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("V290 completed_at_s must be finite and non-negative when supplied")
    number = float(value)
    if not math.isfinite(number) or number < 0:
        raise ValueError("V290 completed_at_s must be finite and non-negative")
    return number


def _rank_session(
    session: str,
    driver_ids: list[str],
    attempts: list[dict[str, Any]],
    expected_ids: set[str],
    require_complete: bool,
) -> list[dict[str, Any]]:
    counts = Counter()
    best: dict[str, dict[str, Any]] = {}
    for attempt in attempts:
        if not isinstance(attempt, dict):
            raise ValueError(f"V290 {session} attempts must be objects")
        driver_id = attempt.get("driver_id")
        if driver_id not in set(driver_ids):
            raise ValueError(f"V290 {session} contains an unknown driver: {driver_id!r}")
        counts[driver_id] += 1
        if counts[driver_id] > MAX_ATTEMPTS_PER_DRIVER_PER_SESSION:
            raise ValueError(f"V290 {session} allows at most two observed attempts per driver")
        completed_at = _completed_at(attempt.get("completed_at_s"))
        lap_time = round(float(attempt["lap_time_s"]), 9)
        candidate = {**attempt, "lap_time_s": lap_time, "completed_at_s": completed_at}
        previous = best.get(driver_id)
        if previous is None or lap_time < previous["lap_time_s"]:
            best[driver_id] = candidate
        elif lap_time == previous["lap_time_s"]:
            if completed_at is None or previous["completed_at_s"] is None:
                raise ValueError(
                    f"V290 {session} equal best attempts for {driver_id} require completed_at_s"
                )
            if completed_at == previous["completed_at_s"]:
                raise ValueError(
                    f"V290 {session} cannot resolve equal best attempts for {driver_id}: "
                    "completion timestamps are identical"
                )
            if completed_at < previous["completed_at_s"]:
                best[driver_id] = candidate

    # V286 remains the authoritative validator for session, roster, sectors and lap reconciliation.
    build_qualifying_timing_table_v286(session, driver_ids, attempts)
    if not set(best).issubset(expected_ids):
        raise ValueError(f"V290 {session} contains a driver outside the required session roster")
    if require_complete and set(best) != expected_ids:
        raise ValueError(
            f"V290 {session} requires observed laps from exactly {len(expected_ids)} drivers"
        )

    ranked = list(best.values())
    by_lap: dict[float, list[dict[str, Any]]] = {}
    for row in ranked:
        by_lap.setdefault(row["lap_time_s"], []).append(row)
    for lap_time, tied in by_lap.items():
        if len(tied) > 1:
            achieved = [row["completed_at_s"] for row in tied]
            if any(value is None for value in achieved):
                raise ValueError(
                    f"V290 {session} equal {lap_time:.9f}s laps require completed_at_s for every tied driver"
                )
            if len(set(achieved)) != len(achieved):
                raise ValueError(
                    f"V290 {session} cannot resolve equal {lap_time:.9f}s laps: "
                    "completion timestamps are identical"
                )
    return sorted(ranked, key=lambda row: (
        row["lap_time_s"],
        row["completed_at_s"] if row["completed_at_s"] is not None else 0.0,
    ))


def build_qualifying_session_table_v290(
    session: str,
    official_roster: Iterable[dict[str, Any]],
    observed_attempts: Iterable[dict[str, Any]],
) -> dict[str, Any]:
    """Return a live Q1/Q2 timing table with chronological equal-time ranking."""
    roster = list(official_roster)
    if len(roster) != 18 or any(not isinstance(row, dict) for row in roster):
        raise ValueError("V290 requires the official 18-driver roster")
    driver_ids = [row.get("driver") for row in roster]
    if any(not isinstance(item, str) or not item.strip() for item in driver_ids):
        raise ValueError("V290 roster requires 18 non-empty driver names")
    if len(set(driver_ids)) != 18:
        raise ValueError("V290 official driver names must be unique")
    attempts = list(observed_attempts)
    # Validate even when the session is incomplete; V286 preserves missing drivers unranked.
    table = build_qualifying_timing_table_v286(session, driver_ids, attempts)
    ranked = _rank_session(session, driver_ids, attempts, set(driver_ids), False)
    rows = [
        {
            "position": position,
            "driver_id": row["driver_id"],
            "attempt_id": row["attempt_id"],
            "lap_time_s": row["lap_time_s"],
            "sector_times_s": row["sector_times_s"],
            "completed_at_s": row["completed_at_s"],
        }
        for position, row in enumerate(ranked, start=1)
    ]
    present = {row["driver_id"] for row in rows}
    rows.extend({
        "position": None, "driver_id": driver_id, "attempt_id": None,
        "lap_time_s": None, "sector_times_s": None, "completed_at_s": None,
    } for driver_id in driver_ids if driver_id not in present)
    return {
        "version": VERSION,
        "session": session,
        "observed_attempt_count": table["observed_attempt_count"],
        "classified_driver_count": len(ranked),
        "unclassified_driver_count": 18 - len(ranked),
        "equal_time_rule": "earliest_completed_equal_lap_first",
        "drivers": rows,
    }


def build_qualifying_grid_v290(
    official_roster: Iterable[dict[str, Any]],
    q1_attempts: Iterable[dict[str, Any]],
    q2_attempts: Iterable[dict[str, Any]],
) -> dict[str, Any]:
    """Build the complete Q1(18→9)/Q2(9) grid using actual lap completion order."""
    roster = list(official_roster)
    if len(roster) != 18 or any(not isinstance(row, dict) for row in roster):
        raise ValueError("V290 requires the official 18-driver roster")
    driver_ids = [row.get("driver") for row in roster]
    if any(not isinstance(item, str) or not item.strip() for item in driver_ids):
        raise ValueError("V290 roster requires 18 non-empty driver names")
    if len(set(driver_ids)) != 18:
        raise ValueError("V290 official driver names must be unique")
    team_by_driver = {row["driver"]: row.get("team") for row in roster}

    q1_rows = _rank_session("Q1", driver_ids, list(q1_attempts), set(driver_ids), True)
    q1_qualifiers = {row["driver_id"] for row in q1_rows[:Q1_ADVANCERS]}
    q2_rows = _rank_session("Q2", driver_ids, list(q2_attempts), q1_qualifiers, True)
    if {row["driver_id"] for row in q2_rows} != q1_qualifiers:
        raise ValueError("V290 Q2 must contain exactly the nine Q1 qualifiers")

    ordered_ids = [row["driver_id"] for row in q2_rows]
    ordered_ids.extend(row["driver_id"] for row in q1_rows[Q1_ADVANCERS:])
    checked_grid = build_starting_grid_v187(ordered_ids, driver_ids)
    rows_by_driver = {
        row["driver_id"]: (row, "Q2") for row in q2_rows
    }
    rows_by_driver.update({
        row["driver_id"]: (row, "Q1") for row in q1_rows[Q1_ADVANCERS:]
    })
    grid = []
    for slot in checked_grid.slots:
        row, source_session = rows_by_driver[slot.car_id]
        grid.append({
            "position": slot.position,
            "driver": slot.car_id,
            "team": team_by_driver[slot.car_id],
            "source_session": source_session,
            "best_lap_time_s": row["lap_time_s"],
            "completed_at_s": row["completed_at_s"],
            "sector_times_s": row["sector_times_s"],
        })
    return {
        "version": VERSION,
        "format": "Q1_18_to_9_then_Q2_9",
        "q1_driver_count": 18,
        "q1_qualified_count": 9,
        "q2_driver_count": 9,
        "grid_driver_count": 18,
        "grid": grid,
        "tie_policy": "earliest_completed_equal_lap_first",
        "completion_time_basis": "seconds_since_session_start",
        "source_policy": "observed_attempts_only",
        "attempt_policy": "maximum_two_per_driver_per_session",
        "synthetic_times_generated": False,
    }


__all__ = ["VERSION", "Q1_ADVANCERS", "MAX_ATTEMPTS_PER_DRIVER_PER_SESSION",
           "build_qualifying_session_table_v290", "build_qualifying_grid_v290"]
