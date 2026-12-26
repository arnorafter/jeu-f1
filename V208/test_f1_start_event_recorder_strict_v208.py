from dataclasses import replace
import pytest

from f1_starting_grid_v187 import StartingGridSlotV187, StartingGridV187
from f1_start_event_recorder_v207 import record_start_procedure_v207
from f1_start_event_recorder_v208 import record_start_procedure_v208

CAR_IDS = tuple(f"CAR-{index:02d}" for index in range(1, 19))
GRID = StartingGridV187(tuple(
    StartingGridSlotV187(position=index, car_id=car_id)
    for index, car_id in enumerate(CAR_IDS, 1)
))
LIGHTS = (1.0, 2.0, 3.0, 4.0, 5.0)


def make_movements():
    return {car_id: 7.2 + index * 0.01 for index, car_id in enumerate(CAR_IDS)}


def record_v208(**overrides):
    args = {
        "grid": GRID,
        "expected_car_ids": CAR_IDS,
        "formation_lap_status": "COMPLETED",
        "lights_on_timestamps_s": LIGHTS,
        "lights_out_timestamp_s": 7.0,
        "movement_timestamps_s": make_movements(),
        "player_car_id": CAR_IDS[0],
    }
    args.update(overrides)
    return record_start_procedure_v208(**args)


def test_v208_preserves_v207_evidence_for_valid_numeric_inputs():
    args = {
        "grid": GRID,
        "expected_car_ids": CAR_IDS,
        "formation_lap_status": "COMPLETED",
        "lights_on_timestamps_s": LIGHTS,
        "lights_out_timestamp_s": 7,
        "movement_timestamps_s": make_movements(),
        "player_car_id": CAR_IDS[0],
    }
    assert record_start_procedure_v208(**args) == record_start_procedure_v207(**args)


@pytest.mark.parametrize("bad", [True, False, "1.25", float("nan"), float("inf"), -float("inf")])
def test_v208_rejects_invalid_light_timestamps(bad):
    lights = list(LIGHTS)
    lights[2] = bad
    with pytest.raises(ValueError, match="starting-light timestamp"):
        record_v208(lights_on_timestamps_s=lights)


@pytest.mark.parametrize("bad", [True, "7.0", float("nan"), float("inf")])
def test_v208_rejects_invalid_lights_out_timestamp(bad):
    with pytest.raises(ValueError, match="lights-out timestamp"):
        record_v208(lights_out_timestamp_s=bad)


@pytest.mark.parametrize("bad", [True, "7.2", float("nan"), float("inf"), -float("inf")])
def test_v208_rejects_invalid_movement_timestamps(bad):
    movements = make_movements()
    movements[CAR_IDS[0]] = bad
    with pytest.raises(ValueError, match="movement timestamp"):
        record_v208(movement_timestamps_s=movements)


def test_v208_preserves_missing_movement_samples():
    movements = make_movements()
    movements[CAR_IDS[2]] = None
    result = record_v208(movement_timestamps_s=movements)
    assert result.cars[2].assessment == "NO_MOVEMENT_SAMPLE"
    assert result.cars[2].false_start is None


def test_v208_rejects_text_as_the_light_sequence_container():
    with pytest.raises(ValueError, match="sequence of numbers"):
        record_v208(lights_on_timestamps_s="12345")


def test_v208_rejects_non_mapping_movement_input():
    with pytest.raises(ValueError, match="car-ID mapping"):
        record_v208(movement_timestamps_s=[7.2] * 18)
