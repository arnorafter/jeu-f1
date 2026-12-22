import csv
from pathlib import Path
import pytest
from f1_driver_ai_v51 import DriverProfileV51
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_integrated_race_engine_v86 import PitPlanV86, RaceCarV86, RaceConfigV86
from f1_v86_force_balance_v168 import (VehicleForceParametersV168,VehicleForceCommandV168,
    ForceInputFrameV168,simulate_v86_force_balance_v168)
ROOT=Path(__file__).resolve().parents[1]/"V86"

def make_cars():
    with (ROOT/"V53_official_driver_roster.csv").open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
    return [RaceCarV86(f"CAR-{i:02d}",DriverProfileV51.from_mapping(row),90+(i%6)*.08,30,"Medium")
        for i,row in enumerate(rows,1)]

def make_config(cars):
    return RaceConfigV86(race_laps=3,circuit=CircuitProfile("V168 Test GP",5.0),
        weather=Weather(air_temp_c=22,track_temp_c=30),pit_lane_loss_s=18,
        pit_plans=tuple(PitPlanV86(2,c.car_id,"Soft") for c in cars))

def make_inputs(cars,throttle=100,brake=0):
    command={c.car_id:VehicleForceCommandV168(throttle,brake,0.0) for c in cars}
    return [ForceInputFrameV168(0.0,1,command),ForceInputFrameV168(.1,1,command),
        ForceInputFrameV168(.2,2,command)]

def make_params(cars):
    return [VehicleForceParametersV168(c.car_id,800,1.5,.015,12000,24000) for c in cars]

def run(cars,inputs=None):
    return simulate_v86_force_balance_v168(cars,make_config(cars),make_params(cars),
        inputs or make_inputs(cars),dt_s=.1)

def test_v168_force_balance_integrates_18_cars_and_v86_fuel_mass():
    cars=make_cars(); result=run(cars)
    assert len(result.race_result.final_standings)==18
    assert len(result.frames)==3 and all(len(f.vehicles)==18 for f in result.frames)
    cid=cars[0].car_id
    assert result.frames[0].vehicles[cid].fuel_mass_kg==pytest.approx(30)
    assert result.frames[2].vehicles[cid].fuel_mass_kg<result.frames[0].vehicles[cid].fuel_mass_kg
    assert result.coupling_status.startswith("V86_FUEL_MASS_LINKED")

def test_v168_newton_balance_matches_force_over_mass():
    cars=make_cars(); result=run(cars); state=result.frames[1].vehicles[cars[0].car_id]
    mass=800+state.fuel_mass_kg
    expected=(12000-0.5*1.225*1.5*0.0-0.015*mass*9.80665)/mass
    assert state.acceleration_mps2==pytest.approx(expected,abs=1e-5)

def test_v168_rejects_simultaneous_throttle_and_brake():
    cars=make_cars()
    with pytest.raises(ValueError,match="simultaneous"):
        run(cars,make_inputs(cars,80,20))

def test_v168_rejects_incomplete_grid_or_irregular_time_step():
    cars=make_cars(); bad=make_inputs(cars)
    from dataclasses import replace
    incomplete=replace(bad[1],commands={k:v for k,v in bad[1].commands.items() if k!=cars[0].car_id})
    with pytest.raises(ValueError,match="exact V86 car IDs"):
        run(cars,[bad[0],incomplete,bad[2]])
    irregular=[bad[0],replace(bad[1],timestamp_s=.15),bad[2]]
    with pytest.raises(ValueError,match="spacing"):
        run(cars,irregular)
