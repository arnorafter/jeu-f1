import pytest

from f1_time_step_motion_engine_v161 import MotionFrameV161, MotionRunV161, MotionStateV161
from f1_starting_grid_v187 import StartingGridSlotV187, StartingGridV187
from f1_start_procedure_v210 import build_start_signal_v210
from f1_formation_start_bridge_v214 import run_formation_then_start_v214

IDS = tuple(f"CAR-{i:02d}" for i in range(1, 19))
GRID = StartingGridV187(tuple(StartingGridSlotV187(i, cid) for i, cid in enumerate(IDS, 1)))


def make_motion(*, missing_car=None, bad_speed=None, length=1000.0):
    frames = []
    for step in range(101):
        vehicles = {}
        for cid in IDS:
            if cid == missing_car and step == 4:
                continue
            speed = 360.0 if cid != bad_speed else 0.0
            vehicles[cid] = MotionStateV161(cid, step * 10.0, speed, 100.0, 0.0, 0.0)
        frames.append(MotionFrameV161(round(step * 0.1, 9), vehicles))
    return MotionRunV161(tuple(frames), length, 0.1)


def movement_samples(seed=42, false_start=()):
    signal = build_start_signal_v210(seed=seed)
    return {
        cid: signal.lights_out_timestamp_s - 0.01 if cid in false_start
        else signal.lights_out_timestamp_s + 0.25 + i / 1000
        for i, cid in enumerate(IDS)
    }


def run(**overrides):
    args = dict(
        grid=GRID,
        expected_car_ids=IDS,
        motion_run=make_motion(),
        track_length_m=1000.0,
        grid_gaps_m=[10.0] * 17,
        max_duration_s=20.0,
        player_car_id=IDS[0],
        seed=42,
        movement_timestamps_s=movement_samples(),
    )
    args.update(overrides)
    return run_formation_then_start_v214(**args)


def test_v214_runs_formation_and_only_then_evaluates_start():
    result = run()
    assert result.formation_lap.car_order == IDS
    assert len(result.formation_lap.cars) == 18
    assert result.formation_lap.cars[-1].finish_time_s >= result.formation_lap.cars[0].finish_time_s
    assert result.formation_lap.physical_lap_simulated is True
    assert result.start_procedure.formation_lap.physical_lap_simulated is False
    assert result.bridge_status == "V161_SPEED_SAMPLES_TO_V212_FORMATION_TO_V210_START"
    assert "V91 tyre, fuel and engine states are not causally advanced" in result.limitation


def test_v214_passes_false_start_assessment_to_existing_v210_rules():
    samples = movement_samples(false_start=(IDS[0],))
    result = run(movement_timestamps_s=samples)
    row = next(x for x in result.start_procedure.car_assessments if x.car_id == IDS[0])
    assert row.false_start is True
    assert row.penalty_seconds == 5.0


def test_v214_rejects_motion_frames_missing_a_grid_car():
    with pytest.raises(ValueError, match="exact 18 grid cars"):
        run(motion_run=make_motion(missing_car=IDS[-1]))


def test_v214_rejects_zero_speed_instead_of_fabricating_a_speed():
    with pytest.raises(ValueError, match="positive finite speed"):
        run(motion_run=make_motion(bad_speed=IDS[0]))


def test_v214_rejects_motion_on_a_different_circuit_length():
    with pytest.raises(ValueError, match="circuit length"):
        run(motion_run=make_motion(length=999.0))


def test_v214_rejects_grid_order_mismatch():
    with pytest.raises(ValueError, match="exact starting-grid order"):
        run(expected_car_ids=tuple(reversed(IDS)))


def test_v214_requires_all_18_movement_timestamps():
    samples = movement_samples()
    samples.pop(IDS[-1])
    with pytest.raises(ValueError, match="exact 18 grid cars"):
        run(movement_timestamps_s=samples)
