import pytest

from f1_safety_car_schedule_v99 import (
    SafetyCarIntervalV99,
    build_safety_car_schedule_v99,
)


def test_empty_incidents_preserve_no_safety_car_schedule():
    assert build_safety_car_schedule_v99(12, ()).safety_car_laps == ()


def test_intervals_are_sorted_and_overlapping_or_adjacent_ranges_coalesce():
    result = build_safety_car_schedule_v99(12, (
        SafetyCarIntervalV99(7, 8, "B"),
        SafetyCarIntervalV99(2, 3, "A"),
        SafetyCarIntervalV99(4, 5, "C"),
        SafetyCarIntervalV99(8, 9, "D"),
    ))
    assert result.safety_car_laps == (2, 3, 4, 5, 7, 8, 9)
    assert result.source_incident_ids == ("B", "A", "C", "D")


@pytest.mark.parametrize("interval", [
    SafetyCarIntervalV99(0, 2, "outside-start"),
    SafetyCarIntervalV99(4, 13, "outside-end"),
    SafetyCarIntervalV99(5, 4, "reversed"),
    SafetyCarIntervalV99(1, 2, ""),
])
def test_invalid_intervals_are_rejected(interval):
    with pytest.raises(ValueError):
        build_safety_car_schedule_v99(12, (interval,))


def test_duplicate_incident_ids_are_rejected():
    with pytest.raises(ValueError, match="unique"):
        build_safety_car_schedule_v99(12, (
            SafetyCarIntervalV99(2, 3, "same"),
            SafetyCarIntervalV99(5, 6, "same"),
        ))


def test_invalid_race_distance_is_rejected():
    with pytest.raises(ValueError):
        build_safety_car_schedule_v99(1, ())
