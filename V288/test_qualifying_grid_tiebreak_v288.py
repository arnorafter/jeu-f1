import pytest

from V288.qualifying_grid_tiebreak_v288 import build_qualifying_grid_v288

ROSTER = [f"driver-{i:02d}" for i in range(1, 19)]


def attempt(i, lap, completed):
    return {
        "attempt_id": f"attempt-{i:02d}",
        "driver_id": ROSTER[i - 1],
        "lap_time_s": lap,
        "sector_times_s": [lap / 4, lap / 2, lap / 4],
        "completed_at_s": completed,
    }


def full_field():
    return [attempt(i, 80.0 + i / 100, float(i)) for i in range(1, 19)]


def test_equal_lap_time_goes_to_driver_who_completed_it_first():
    attempts = full_field()
    attempts[0] = attempt(1, 80.0, 120.0)
    attempts[1] = attempt(2, 80.0, 95.0)
    result = build_qualifying_grid_v288("Q1", ROSTER, attempts)
    assert result["drivers"][0]["driver_id"] == ROSTER[1]
    assert result["drivers"][1]["driver_id"] == ROSTER[0]
    assert result["starting_grid"][0] == {"position": 1, "car_id": ROSTER[1]}
    assert result["tie_break_rule"] == "earliest_completed_equal_lap_first"


def test_fastest_lap_is_selected_and_earliest_duplicate_best_attempt_wins():
    attempts = full_field()
    attempts.extend([
        {**attempt(1, 79.5, 110.0), "attempt_id": "driver-1-later-fast"},
        {**attempt(1, 79.5, 90.0), "attempt_id": "driver-1-earlier-fast"},
    ])
    result = build_qualifying_grid_v288("Q2", ROSTER, attempts)
    first = next(row for row in result["drivers"] if row["driver_id"] == ROSTER[0])
    assert first["attempt_id"] == "driver-1-earlier-fast"
    assert first["completed_at_s"] == 90.0


def test_missing_completion_time_is_rejected():
    attempts = full_field()
    del attempts[0]["completed_at_s"]
    with pytest.raises(ValueError, match="completed_at_s"):
        build_qualifying_grid_v288("Q1", ROSTER, attempts)


def test_identical_timestamps_for_equal_laps_are_rejected_as_ambiguous():
    attempts = full_field()
    attempts[0] = attempt(1, 80.0, 50.0)
    attempts[1] = attempt(2, 80.0, 50.0)
    with pytest.raises(ValueError, match="timestamps are identical"):
        build_qualifying_grid_v288("Q1", ROSTER, attempts)


def test_grid_is_not_built_when_one_driver_has_no_timed_lap():
    attempts = full_field()[:-1]
    with pytest.raises(ValueError, match="all 18 drivers"):
        build_qualifying_grid_v288("Q1", ROSTER, attempts)


def test_q3_and_free_practice_are_not_accepted():
    for session in ("Q3", "EL1", "EL2", "EL3"):
        with pytest.raises(ValueError):
            build_qualifying_grid_v288(session, ROSTER, full_field())
