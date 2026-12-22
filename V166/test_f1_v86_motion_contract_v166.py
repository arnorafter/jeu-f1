import csv
from pathlib import Path

import pytest

from f1_driver_ai_v51 import DriverProfileV51
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_integrated_race_engine_v86 import PitPlanV86, RaceCarV86, RaceConfigV86
from f1_time_step_motion_engine_v161 import (
    CarDynamicsV161, TrackProfileV161, TrackSpeedPointV161, simulate_motion_v161,
)
from f1_v86_motion_contract_v166 import simulate_v86_with_motion_v166


ROOT = Path(__file__).resolve().parents[1] / "V86"


def make_cars():
    with (ROOT / "V53_official_driver_roster.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return [RaceCarV86(
        car_id=f"CAR-{i:02d}", profile=DriverProfileV51.from_mapping(row),
        base_lap_time_s=90.0 + (i % 6) * .08,
        initial_fuel_kg=30.0, starting_compound="Medium",
    ) for i, row in enumerate(rows, 1)]


def make_config(cars):
    return RaceConfigV86(
        race_laps=3,
        circuit=CircuitProfile("V166 Test GP", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        pit_plans=tuple(PitPlanV86(2, c.car_id, "Soft") for c in cars),
    )


def make_motion(cars, length=5000.0, provenance="SIMULATION_GENERATED"):
    points = [
        TrackSpeedPointV161(0, 180), TrackSpeedPointV161(1250, 180),
        TrackSpeedPointV161(2500, 120), TrackSpeedPointV161(3750, 120),
    ]
    track = TrackProfileV161(length, points)
    dynamics = [CarDynamicsV161(c.car_id, 5, 8, 220, initial_speed_kmh=120) for c in cars]
    run = simulate_motion_v161(track, dynamics, duration_s=1.0, dt_s=.1)
    from dataclasses import replace
    return replace(run, provenance=provenance)


def test_v86_result_is_bound_to_full_18_car_motion_stream():
    cars = make_cars()
    result = simulate_v86_with_motion_v166(cars, make_config(cars), make_motion(cars))
    assert len(result.race_result.final_standings) == 18
    assert result.motion_snapshot_count == 11
    assert result.motion_tick_count == 198
    assert len(result.progress_stream.car_ids) == 18
    assert result.provenance == "SIMULATION_GENERATED"
    assert result.linkage_status == "EXTERNAL_PARAMETERIZED_MOTION_NOT_NATIVE_V86_PHYSICS"
    assert "not yet causally or temporally coupled" in result.limitation


def test_circuit_length_mismatch_is_rejected():
    cars = make_cars()
    with pytest.raises(ValueError, match="circuit length"):
        simulate_v86_with_motion_v166(cars, make_config(cars), make_motion(cars, 4900))


def test_non_simulated_provenance_is_rejected():
    cars = make_cars()
    with pytest.raises(ValueError, match="simulated motion"):
        simulate_v86_with_motion_v166(
            cars, make_config(cars), make_motion(cars, provenance="REAL_SYNCHRONIZED_TELEMETRY")
        )


def test_incomplete_motion_grid_is_rejected():
    cars = make_cars()
    run = make_motion(cars)
    from dataclasses import replace
    frames = list(run.frames)
    frames[0] = replace(frames[0], vehicles={
        k: v for k, v in frames[0].vehicles.items() if k != cars[0].car_id
    })
    bad = replace(run, frames=tuple(frames))
    with pytest.raises(ValueError, match="exact V86 car IDs"):
        simulate_v86_with_motion_v166(cars, make_config(cars), bad)
