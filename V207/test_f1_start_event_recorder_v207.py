from dataclasses import replace
import pytest

from f1_starting_grid_v187 import StartingGridSlotV187, StartingGridV187
from f1_start_event_recorder_v207 import record_start_procedure_v207


CAR_IDS = tuple(f"CAR-{index:02d}" for index in range(1, 19))
GRID = StartingGridV187(tuple(
    StartingGridSlotV187(position=index, car_id=car_id)
    for index, car_id in enumerate(CAR_IDS, 1)
))
LIGHTS = (1.0, 2.0, 3.0, 4.0, 5.0)


def make_movements():
    return {car_id: 5.2 + index * 0.01 for index, car_id in enumerate(CAR_IDS)}


def record(**overrides):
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
    return record_start_procedure_v207(**args)


def test_v207_records_five_lights_variable_delay_and_all_18_reactions():
    result = record()
    assert len(result.lights_on_timestamps_s) == 5
    assert result.variable_lights_out_delay_s == pytest.approx(2.0)
    assert len(result.cars) == 18
    assert result.cars[0].reaction_time_s == pytest.approx(0.0) if result.cars[0].movement_timestamp_s == 7.0 else result.cars[0].reaction_time_s is not None
    assert result.penalties_applied == ()
    assert result.launch_quality_status == "NOT_CLASSIFIED_NO_VALIDATED_REACTION_THRESHOLD"


def test_v207_flags_only_movement_strictly_before_lights_out():
    movements = make_movements()
    movements[CAR_IDS[0]] = 6.99
    movements[CAR_IDS[1]] = 7.0
    result = record(movement_timestamps_s=movements)
    assert result.false_start_car_ids == (CAR_IDS[0],)
    assert result.cars[0].false_start is True
    assert result.cars[0].assessment == "ANTICIPATION_RECORDED"
    assert result.cars[0].reaction_time_s is None
    assert result.cars[1].false_start is False
    assert result.cars[1].reaction_time_s == pytest.approx(0.0)


def test_v207_preserves_any_positive_lights_out_delay_without_a_fixed_range():
    result = record(lights_out_timestamp_s=19.75)
    assert result.variable_lights_out_delay_s == pytest.approx(14.75)


def test_v207_accepts_missing_movement_sample_without_inference():
    movements = make_movements()
    movements[CAR_IDS[3]] = None
    result = record(movement_timestamps_s=movements)
    assert result.cars[3].assessment == "NO_MOVEMENT_SAMPLE"
    assert result.cars[3].false_start is None
    assert result.cars[3].reaction_time_s is None


def test_v207_rejects_light_count_and_non_monotonic_sequence():
    with pytest.raises(ValueError, match="exactly five"):
        record(lights_on_timestamps_s=LIGHTS[:4])
    with pytest.raises(ValueError, match="strictly increasing"):
        record(lights_on_timestamps_s=(1, 2, 2, 4, 5))


def test_v207_rejects_lights_out_before_or_at_fifth_light():
    with pytest.raises(ValueError, match="after the fifth light"):
        record(lights_out_timestamp_s=5.0)


def test_v207_requires_complete_grid_movement_map_and_valid_player():
    movements = make_movements()
    movements.pop(CAR_IDS[-1])
    with pytest.raises(ValueError, match="exact 18 grid"):
        record(movement_timestamps_s=movements)
    with pytest.raises(ValueError, match="player car"):
        record(player_car_id="UNKNOWN")


def test_v207_keeps_formation_lap_status_as_evidence_not_an_assumed_rule():
    result = record(formation_lap_status="NOT_RECORDED")
    assert result.formation_lap_status == "NOT_RECORDED"
    assert result.provenance == "EXTERNAL_EVENT_TIMESTAMPS_NO_SYNTHETIC_TIMING"
