import pytest

from f1_starting_grid_v187 import StartingGridSlotV187, StartingGridV187
from f1_start_procedure_v210 import (
    FALSE_START_PENALTY_S,
    build_formation_lap_plan_v210,
    build_start_signal_v210,
    classify_reaction_v210,
    evaluate_start_v210,
)

CAR_IDS = tuple(f"CAR-{i:02d}" for i in range(1, 19))
GRID = StartingGridV187(tuple(StartingGridSlotV187(i, car) for i, car in enumerate(CAR_IDS, 1)))


def movements(signal, *, false_start_ids=(), reaction=0.25):
    result = {}
    for i, car in enumerate(CAR_IDS):
        if car in false_start_ids:
            result[car] = signal.lights_out_timestamp_s - 0.01
        else:
            result[car] = signal.lights_out_timestamp_s + reaction + i / 1000
    return result


def test_formation_lap_is_one_lap_in_grid_order_with_pole_sitter_leading():
    plan = build_formation_lap_plan_v210(GRID, CAR_IDS)
    assert plan.laps == 1
    assert plan.car_order == CAR_IDS
    assert plan.pole_sitter_car_id == CAR_IDS[0]
    assert plan.restore_order_exception is True
    assert plan.physical_lap_simulated is False


def test_signal_has_five_red_lights_one_second_apart_after_five_second_blue():
    signal = build_start_signal_v210(seed=42)
    assert signal.blue_prestart_duration_s == 5.0
    assert signal.red_light_timestamps_s == (5.0, 6.0, 7.0, 8.0, 9.0)
    assert all(b - a == 1.0 for a, b in zip(signal.red_light_timestamps_s, signal.red_light_timestamps_s[1:]))
    assert 1.0 <= signal.lights_out_delay_after_fifth_red_s <= 3.0


def test_seeded_signal_is_reproducible_and_seed_changes_delay():
    assert build_start_signal_v210(seed=7) == build_start_signal_v210(seed=7)
    assert build_start_signal_v210(seed=7).lights_out_delay_after_fifth_red_s != build_start_signal_v210(seed=8).lights_out_delay_after_fifth_red_s


@pytest.mark.parametrize(("seconds", "expected"), [
    (0.0, "EXCEPTIONAL"), (0.20, "EXCEPTIONAL"),
    (0.21, "EXCELLENT"), (0.30, "EXCELLENT"),
    (0.31, "GOOD"), (0.40, "GOOD"),
    (0.41, "AVERAGE"), (0.50, "AVERAGE"),
    (0.51, "SLOW"), (0.65, "SLOW"),
    (0.651, "POOR"), (None, "NO_MOVEMENT_SAMPLE"),
    (-0.001, "FALSE_START"),
])
def test_reaction_categories_and_boundaries(seconds, expected):
    assert classify_reaction_v210(seconds) == expected


def test_false_start_receives_exactly_five_seconds_and_slow_reaction_no_penalty():
    signal = build_start_signal_v210(seed=17)
    samples = movements(signal, false_start_ids=(CAR_IDS[0],), reaction=0.70)
    result = evaluate_start_v210(
        GRID, CAR_IDS, player_car_id=CAR_IDS[0], seed=17,
        formation_lap_status="COMPLETED", movement_timestamps_s=samples,
    )
    rows = {row.car_id: row for row in result.car_assessments}
    assert rows[CAR_IDS[0]].false_start is True
    assert rows[CAR_IDS[0]].penalty_seconds == FALSE_START_PENALTY_S
    assert rows[CAR_IDS[1]].reaction_category == "POOR"
    assert rows[CAR_IDS[1]].penalty_seconds == 0.0
    assert result.total_false_start_penalty_seconds == 5.0
    assert result.movement_report.inferred_positions_gained is False


def test_all_18_cars_are_assessed_and_missing_sample_stays_missing():
    signal = build_start_signal_v210(seed=3)
    samples = movements(signal)
    samples[CAR_IDS[4]] = None
    result = evaluate_start_v210(
        GRID, CAR_IDS, player_car_id=CAR_IDS[0], seed=3,
        formation_lap_status="COMPLETED", movement_timestamps_s=samples,
    )
    assert len(result.car_assessments) == 18
    assert result.car_assessments[4].reaction_category == "NO_MOVEMENT_SAMPLE"
    assert result.car_assessments[4].penalty_seconds == 0.0


def test_start_rejects_uncompleted_formation_lap():
    with pytest.raises(ValueError, match="formation lap"):
        evaluate_start_v210(
            GRID, CAR_IDS, player_car_id=CAR_IDS[0], seed=1,
            formation_lap_status="NOT_COMPLETED", movement_timestamps_s=movements(build_start_signal_v210(seed=1)),
        )


@pytest.mark.parametrize("bad_seed", [True, 1.5, "1"])
def test_seed_must_be_an_integer(bad_seed):
    with pytest.raises(ValueError, match="seed"):
        build_start_signal_v210(seed=bad_seed)
