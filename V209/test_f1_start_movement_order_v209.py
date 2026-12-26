import pytest

from f1_starting_grid_v187 import StartingGridSlotV187, StartingGridV187
from f1_start_movement_order_v209 import record_start_movement_order_v209

CAR_IDS = tuple(f"CAR-{index:02d}" for index in range(1, 19))
GRID = StartingGridV187(tuple(
    StartingGridSlotV187(position=index, car_id=car_id)
    for index, car_id in enumerate(CAR_IDS, 1)
))
LIGHTS = (1.0, 2.0, 3.0, 4.0, 5.0)


def movements():
    return {car_id: 7.0 + index / 100 for index, car_id in enumerate(CAR_IDS)}


def record(**overrides):
    args = {
        "grid": GRID,
        "expected_car_ids": CAR_IDS,
        "formation_lap_status": "COMPLETED",
        "lights_on_timestamps_s": LIGHTS,
        "lights_out_timestamp_s": 7.0,
        "movement_timestamps_s": movements(),
        "player_car_id": CAR_IDS[0],
    }
    args.update(overrides)
    return record_start_movement_order_v209(**args)


def test_all_18_movements_are_ordered_by_observed_timestamp():
    result = record()
    assert len(result.movement_order) == 18
    assert [row.movement_order_rank for row in result.movement_order] == list(range(1, 19))
    assert result.movement_order[0].car_id == CAR_IDS[0]
    assert result.movement_order[-1].car_id == CAR_IDS[-1]


def test_equal_timestamps_share_competition_rank_without_arbitrary_tiebreak():
    samples = movements()
    samples[CAR_IDS[0]] = 7.0
    samples[CAR_IDS[1]] = 7.0
    samples[CAR_IDS[2]] = 7.02
    result = record(movement_timestamps_s=samples)
    rows = {row.car_id: row for row in result.movement_order}
    assert rows[CAR_IDS[0]].movement_order_rank == 1
    assert rows[CAR_IDS[1]].movement_order_rank == 1
    assert rows[CAR_IDS[2]].movement_order_rank == 3


def test_missing_movement_remains_unranked_and_uninferred():
    samples = movements()
    samples[CAR_IDS[4]] = None
    result = record(movement_timestamps_s=samples)
    row = result.movement_order[4]
    assert row.movement_order_rank is None
    assert row.assessment == "NO_MOVEMENT_SAMPLE"
    assert result.inferred_positions_gained is False


def test_anticipation_is_preserved_but_not_converted_to_a_penalty():
    samples = movements()
    samples[CAR_IDS[0]] = 6.99
    result = record(movement_timestamps_s=samples)
    assert result.evidence.false_start_car_ids == (CAR_IDS[0],)
    assert result.penalties_applied == ()
    assert result.launch_quality_status == "NOT_CLASSIFIED_NO_VALIDATED_LAUNCH_CRITERION"


def test_invalid_timestamp_is_rejected_by_strict_v208_boundary():
    samples = movements()
    samples[CAR_IDS[0]] = True
    with pytest.raises(ValueError, match="numeric timestamp"):
        record(movement_timestamps_s=samples)
