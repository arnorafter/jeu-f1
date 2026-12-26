import csv
from dataclasses import replace
from pathlib import Path
import pytest
from f1_driver_ai_v51 import DriverProfileV51
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_integrated_race_engine_v86 import PitPlanV86, RaceCarV86, RaceConfigV86
from f1_v86_force_balance_v168 import VehicleForceParametersV168, VehicleForceCommandV168
from f1_v86_per_car_lap_force_balance_v206 import ForceInputFrameV206, simulate_v86_per_car_lap_force_balance_v206

ROOT = Path(__file__).resolve().parents[1] / "V86"

def make_cars():
    with (ROOT / "V53_official_driver_roster.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    return [RaceCarV86(f"CAR-{i:02d}", DriverProfileV51.from_mapping(row),
        90 + (i % 6) * .08, 30, "Medium") for i, row in enumerate(rows, 1)]

def make_config(cars):
    return RaceConfigV86(race_laps=3, circuit=CircuitProfile("V206 Test GP", 5.0),
        weather=Weather(air_temp_c=22, track_temp_c=30), pit_lane_loss_s=18,
        pit_plans=tuple(PitPlanV86(2, c.car_id, "Soft") for c in cars))

def make_params(cars):
    return [VehicleForceParametersV168(c.car_id, 800, 1.5, .015, 12000, 24000) for c in cars]

def make_inputs(cars, first_car_laps=(1, 2, 2)):
    commands = {c.car_id: VehicleForceCommandV168(100, 0, 0) for c in cars}
    frames = []
    for index, timestamp in enumerate((0.0, .1, .2)):
        laps = {c.car_id: 1 for c in cars}
        laps[cars[0].car_id] = first_car_laps[index]
        frames.append(ForceInputFrameV206(timestamp, laps, commands))
    return frames

def run(cars, inputs=None):
    return simulate_v86_per_car_lap_force_balance_v206(cars, make_config(cars),
        make_params(cars), inputs if inputs is not None else make_inputs(cars), dt_s=.1)

def test_v206_resolves_fuel_mass_per_car_lap_within_one_shared_frame():
    cars = make_cars(); result = run(cars)
    assert len(result.race_result.final_standings) == 18
    assert len(result.frames) == 3 and all(len(f.vehicles) == 18 for f in result.frames)
    first, second = cars[0].car_id, cars[1].car_id
    assert result.frames[1].lap_by_car[first] == 2 and result.frames[1].lap_by_car[second] == 1
    assert result.frames[1].vehicles[first].fuel_mass_kg < result.frames[0].vehicles[first].fuel_mass_kg
    assert result.frames[1].vehicles[second].fuel_mass_kg == pytest.approx(result.frames[0].vehicles[second].fuel_mass_kg)
    assert "PER_CAR_PER_LAP" in result.coupling_status

def test_v206_keeps_v168_force_balance_equation():
    cars = make_cars(); result = run(cars); state = result.frames[1].vehicles[cars[0].car_id]
    mass = 800 + state.fuel_mass_kg
    expected = (12000 - .015 * mass * 9.80665) / mass
    assert state.acceleration_mps2 == pytest.approx(expected, abs=1e-5)

def test_v206_rejects_missing_car_lap_assignment():
    cars = make_cars(); frames = make_inputs(cars)
    bad = replace(frames[1], lap_by_car={k: v for k, v in frames[1].lap_by_car.items() if k != cars[0].car_id})
    with pytest.raises(ValueError, match="lap to the exact 18"): run(cars, [frames[0], bad, frames[2]])

def test_v206_rejects_lap_regression_for_a_car():
    cars = make_cars(); frames = make_inputs(cars, first_car_laps=(1, 2, 1))
    with pytest.raises(ValueError, match="never move backwards"): run(cars, frames)

def test_v206_rejects_lap_outside_race_and_missing_ledger_entry():
    cars = make_cars(); frames = make_inputs(cars); bad = dict(frames[1].lap_by_car); bad[cars[0].car_id] = 4
    with pytest.raises(ValueError, match="within the V86 race"):
        run(cars, [frames[0], replace(frames[1], lap_by_car=bad), frames[2]])

def test_v206_rejects_irregular_clock_and_incomplete_commands():
    cars = make_cars(); frames = make_inputs(cars)
    with pytest.raises(ValueError, match="spacing"):
        run(cars, [frames[0], replace(frames[1], timestamp_s=.15), frames[2]])
    bad = replace(frames[1], commands={k: v for k, v in frames[1].commands.items() if k != cars[0].car_id})
    with pytest.raises(ValueError, match="commands for the exact"):
        run(cars, [frames[0], bad, frames[2]])
