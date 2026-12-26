import csv
from copy import deepcopy
from dataclasses import replace
from pathlib import Path

import pytest

from f1_driver_ai_v51 import DriverProfileV51
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_integrated_race_engine_v91 import (
    PitPlanV91, RaceCarV91, RaceConfigV91, simulate_integrated_race_v91,
)
from f1_physics_state_snapshot_v215 import clone_snapshot_v215

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "V91" / "V53_official_driver_roster.csv"


def official_cars():
    with ROSTER.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    return [
        RaceCarV91(
            car_id=f"CAR-{i:02d}",
            profile=DriverProfileV51.from_mapping(row),
            base_lap_time_s=90.0 + (i % 6) * 0.08,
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
        circuit=CircuitProfile("Synthetic dry test circuit", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        pit_plans=tuple(PitPlanV91(3, car.car_id, "Soft") for car in cars),
        safety_car_laps=(2,),
        seed=20261219,
    )
    values.update(overrides)
    return RaceConfigV91(**values)


def state_signature(snapshot):
    tyre = snapshot.tyre_state
    engine = snapshot.engine_state
    return (
        tyre.compound, tyre.wear, tyre.temperature_c,
        tuple(sorted(engine.health.items())),
        snapshot.fuel_kg, snapshot.elapsed_s, snapshot.race_elapsed_s, snapshot.last_lap_s,
        snapshot.stops, snapshot.last_mode, snapshot.lap_completion_times,
        snapshot.compounds_used,
    )


def test_v215_split_segments_are_physically_identical_to_one_uninterrupted_v91_run():
    cars = official_cars()
    complete_config = race_config(cars)

    uninterrupted = simulate_integrated_race_v91(cars, complete_config)

    formation = simulate_integrated_race_v91(
        cars,
        race_config(cars, end_lap=1, require_two_slick_compounds=False),
    )
    assert len(formation.final_states) == 18
    assert all(len(state.lap_completion_times) == 1 for state in formation.final_states)

    snapshots = {state.car_id: state for state in formation.final_states}
    resumed_cars = [
        replace(
            car,
            initial_fuel_kg=snapshots[car.car_id].fuel_kg,
            starting_compound=snapshots[car.car_id].tyre_state.compound,
            initial_engine_state=deepcopy(snapshots[car.car_id].engine_state),
            initial_state=snapshots[car.car_id],
        )
        for car in cars
    ]
    resumed = simulate_integrated_race_v91(
        resumed_cars,
        race_config(resumed_cars, start_lap=2),
    )

    assert formation.physics_ledger + resumed.physics_ledger == uninterrupted.physics_ledger
    assert formation.decisions + resumed.decisions == uninterrupted.decisions
    assert resumed.pit_events == uninterrupted.pit_events
    assert resumed.final_standings == uninterrupted.final_standings
    assert tuple(map(state_signature, resumed.final_states)) == tuple(
        map(state_signature, uninterrupted.final_states)
    )


def test_v215_snapshot_clone_isolates_mutable_tyre_and_engine_objects():
    cars = official_cars()
    result = simulate_integrated_race_v91(
        cars, race_config(cars, end_lap=1, require_two_slick_compounds=False)
    )
    original = result.final_states[0]
    cloned = clone_snapshot_v215(original)

    assert cloned is not original
    assert cloned.tyre_state is not original.tyre_state
    assert cloned.engine_state is not original.engine_state
    cloned.tyre_state.wear += 0.01
    cloned.engine_state.health["ICE"] -= 1.0
    assert cloned.tyre_state.wear != original.tyre_state.wear
    assert cloned.engine_state.health["ICE"] != original.engine_state.health["ICE"]


def test_v215_snapshot_cannot_be_restored_to_another_car():
    cars = official_cars()
    result = simulate_integrated_race_v91(
        cars, race_config(cars, end_lap=1, require_two_slick_compounds=False)
    )
    wrong_snapshot = result.final_states[0]
    wrong_car = replace(cars[1], initial_state=wrong_snapshot)

    with pytest.raises(ValueError, match="car ID"):
        wrong_car.validate(4)


def test_v91_rejects_invalid_segment_range():
    cars = official_cars()
    with pytest.raises(ValueError, match="segment lap range"):
        simulate_integrated_race_v91(
            cars, race_config(cars, start_lap=3, end_lap=2)
        )
