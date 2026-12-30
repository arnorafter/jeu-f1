import csv
from dataclasses import replace
from pathlib import Path

import pytest

from f1_driver_ai_v51 import DriverProfileV51
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_integrated_race_engine_v91 import (
    PitPlanV91, RaceCarV91, RaceConfigV91, simulate_integrated_race_v91,
)
from f1_time_step_motion_engine_v161 import MotionFrameV161, MotionRunV161, MotionStateV161
from f1_starting_grid_v187 import StartingGridSlotV187, StartingGridV187
from f1_start_procedure_v210 import build_start_signal_v210
from f1_vehicle_potential_v92 import prepare_grid_v92
from f1_formation_race_orchestration_v216 import run_formation_then_race_v216

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "V91" / "V53_official_driver_roster.csv"
IDS = tuple(f"CAR-{i:02d}" for i in range(1, 19))
GRID = StartingGridV187(tuple(StartingGridSlotV187(i, cid) for i, cid in enumerate(IDS, 1)))
TRACK_M = 10_000.0
FORMATION_S = 100.0


def raw_cars(base_lap=100.0):
    with ROSTER.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    return [
        RaceCarV91(
            car_id=IDS[i - 1],
            profile=DriverProfileV51.from_mapping(row),
            base_lap_time_s=base_lap,
            initial_fuel_kg=30.0,
            starting_compound="Medium",
            crew_skill=70,
            pace_variation_s=0.0,
        )
        for i, row in enumerate(rows, 1)
    ]


def race_config(cars, **overrides):
    values = dict(
        race_laps=4,
        circuit=CircuitProfile("Abu Dhabi test", 10.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        pit_plans=tuple(PitPlanV91(3, car.car_id, "Soft") for car in cars),
        seed=20261226,
    )
    values.update(overrides)
    return RaceConfigV91(**values)


def motion_run(speed_kmh=360.0):
    frames = []
    for step in range(1001):
        vehicles = {
            cid: MotionStateV161(cid, step * 10.0, speed_kmh, 100.0, 0.0, 0.0)
            for cid in IDS
        }
        frames.append(MotionFrameV161(round(step * 0.1, 9), vehicles))
    return MotionRunV161(tuple(frames), TRACK_M, 0.1)


def aligned_cars():
    cars = raw_cars()
    config = race_config(cars)
    prepared = prepare_grid_v92(cars, "Abu Dhabi")
    formation_config = replace(
        config, start_lap=1, end_lap=1, formation_lap=True,
        require_two_slick_compounds=False, pit_plans=(),
    )
    baseline = simulate_integrated_race_v91(prepared.cars, formation_config)
    snapshots = {x.car_id: x for x in baseline.final_states}
    prepared_by_id = {x.car_id: x for x in prepared.cars}
    raw_by_id = {x.car_id: x for x in cars}
    calibrated = []
    for car_id in IDS:
        gain = raw_by_id[car_id].base_lap_time_s - prepared_by_id[car_id].base_lap_time_s
        physics_delta = snapshots[car_id].last_lap_s - prepared_by_id[car_id].base_lap_time_s
        calibrated.append(replace(raw_by_id[car_id], base_lap_time_s=FORMATION_S - physics_delta + gain))
    return tuple(calibrated)


def run(**overrides):
    cars = aligned_cars()
    config = race_config(cars)
    signal = build_start_signal_v210(seed=42)
    args = dict(
        cars=cars,
        race_config=config,
        gp="Abu Dhabi",
        grid=GRID,
        expected_car_ids=IDS,
        motion_run=motion_run(),
        track_length_m=TRACK_M,
        grid_gaps_m=(10.0,) * 17,
        max_duration_s=101.0,
        player_car_id=IDS[0],
        seed=42,
        movement_timestamps_s={
            cid: signal.lights_out_timestamp_s + 0.25 + i / 1000.0
            for i, cid in enumerate(IDS)
        },
    )
    args.update(overrides)
    return run_formation_then_race_v216(**args)


def test_v216_runs_18_car_formation_into_same_physical_state_then_full_race():
    result = run()
    assert len(result.formation_physics.final_states) == 18
    assert len(result.formation_start.formation_lap.cars) == 18
    assert len(result.integrated_race.result.final_standings) == 18
    assert len(result.classification.classified_race.classification) == 18
    assert all(abs(delta) <= 1e-6 for _, delta in result.formation_time_deltas_s)

    formation_states = {x.car_id: x for x in result.formation_physics.final_states}
    race_states = {x.car_id: x for x in result.integrated_race.result.final_states}
    assert all(formation_states[cid].race_elapsed_s == 0.0 for cid in IDS)
    assert all(formation_states[cid].elapsed_s == pytest.approx(FORMATION_S, abs=0.001) for cid in IDS)
    assert all(race_states[cid].elapsed_s > formation_states[cid].elapsed_s for cid in IDS)
    assert all(race_states[cid].race_elapsed_s > 0.0 for cid in IDS)
    assert all(row.lap == 4 and row.progress_laps > 3.0 for row in result.integrated_race.result.final_standings)
    race_rows = {row.car_id: row for row in result.integrated_race.result.final_standings}
    assert all(race_states[cid].elapsed_s - race_rows[cid].elapsed_s == pytest.approx(formation_states[cid].elapsed_s, abs=0.001) for cid in IDS)
    first_lap_positions = {row.car_id: row.position_before_lap for row in result.integrated_race.result.decisions if row.lap == 1}
    assert first_lap_positions == {cid: i for i, cid in enumerate(IDS, 1)}
    assert result.integration_status == "V91_FORMATION_STATE_TO_V214_V212_TO_V91_RACE_TO_V211_V95"

    # Physical tyre/fuel/engine integration is applied exactly once per car/lap.
    ledger = result.integrated_race.result.physics_ledger
    assert len(ledger) == 18 * 4
    pairs = [(row.lap, row.car_id) for row in ledger]
    assert len(set(pairs)) == 18 * 4
    assert set(pairs) == {(lap, car_id) for lap in range(1, 5) for car_id in IDS}
    # The lap-3 ledger records the old compound before the pit stop changes it.
    pit_events = result.integrated_race.result.pit_events
    assert len(pit_events) == 18
    lap_three = {(row.car_id, row.compound) for row in ledger if row.lap == 3}
    assert all((event.car_id, event.compound_before) in lap_three for event in pit_events)


def test_v216_allows_distinct_lap_time_models_and_keeps_v91_state_handoff():
    result = run(motion_run=motion_run(speed_kmh=361.0))

    assert len(result.integrated_race.result.final_standings) == 18
    assert any(abs(delta) > 1e-6 for _, delta in result.formation_time_deltas_s)

    assert len(result.formation_physics.final_states) == 18
    assert len(result.formation_time_deltas_s) == 18


def test_v216_requires_the_same_authoritative_circuit_length():
    with pytest.raises(ValueError, match="match the V91 circuit length"):
        run(track_length_m=TRACK_M - 1.0)


def test_v216_rejects_a_previous_race_snapshot_as_new_race_input():
    cars = aligned_cars()
    config = race_config(cars)
    formation_config = replace(
        config, start_lap=1, end_lap=1, formation_lap=True,
        require_two_slick_compounds=False, pit_plans=(),
    )
    snapshot = simulate_integrated_race_v91(
        prepare_grid_v92(cars, "Abu Dhabi").cars, formation_config
    ).final_states[0]
    with pytest.raises(ValueError, match="previous V215 snapshot"):
        run(cars=(replace(cars[0], initial_state=snapshot),) + cars[1:])


def test_v91_formation_phase_cannot_apply_race_pit_or_safety_car_schedules():
    cars = raw_cars()
    config = race_config(
        cars,
        start_lap=1,
        end_lap=1,
        formation_lap=True,
        require_two_slick_compounds=False,
    )
    with pytest.raises(ValueError, match="cannot contain race pit"):
        simulate_integrated_race_v91(cars, config)


def test_v216_false_start_is_applied_to_official_v95_classification():
    signal = build_start_signal_v210(seed=42)
    samples = {
        cid: signal.lights_out_timestamp_s - 0.01 if cid == IDS[0]
        else signal.lights_out_timestamp_s + 0.25 + i / 1000.0
        for i, cid in enumerate(IDS)
    }
    result = run(movement_timestamps_s=samples)
    assert len(result.classification.applied_penalties) == 1
    assert result.classification.applied_penalties[0].car_id == IDS[0]
    assert result.classification.applied_penalties[0].seconds == 5.0



def test_v216_transfers_each_exact_v91_formation_state_into_race(monkeypatch):
    import f1_formation_race_orchestration_v216 as orchestration

    original_simulate = orchestration.simulate_integrated_race_v91
    calls = []

    def capture_simulation(cars, config):
        result = original_simulate(cars, config)
        calls.append((tuple(cars), result))
        return result

    monkeypatch.setattr(orchestration, "simulate_integrated_race_v91", capture_simulation)
    result = run()

    assert len(calls) == 2
    formation_result = calls[0][1]
    race_input_cars = {car.car_id: car for car in calls[1][0]}
    formation_states = {state.car_id: state for state in formation_result.final_states}

    for car_id in IDS:
        car = race_input_cars[car_id]
        state = formation_states[car_id]
        assert car.initial_state == state
        assert car.initial_fuel_kg == state.fuel_kg
        assert car.starting_compound == state.tyre_state.compound
        assert car.initial_engine_state == state.engine_state

    assert result.formation_physics.final_states == formation_result.final_states
