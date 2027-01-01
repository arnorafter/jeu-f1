import csv
from pathlib import Path
from dataclasses import replace
import pytest
from f1_driver_ai_v51 import DriverProfileV51
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_integrated_race_engine_v86 import PitPlanV86, RaceCarV86, RaceConfigV86
from f1_time_step_motion_engine_v161 import CarDynamicsV161, TrackProfileV161, TrackSpeedPointV161, simulate_motion_v161
from V377.lateral_motion_v377 import LateralTargetV377
from V393.track_frame_duel_geometry_v393 import TrackCentrelinePointV393, TrackGeometryV393
from f1_v86_time_step_runtime_v167 import simulate_v86_time_step_v167
ROOT = Path(__file__).resolve().parents[1] / "V86"

def make_cars():
    with (ROOT / "V53_official_driver_roster.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return [RaceCarV86(car_id=f"CAR-{i:02d}", profile=DriverProfileV51.from_mapping(row),
        base_lap_time_s=90.0+(i%6)*.08, initial_fuel_kg=30.0, starting_compound="Medium")
        for i,row in enumerate(rows,1)]

def make_config(cars):
    return RaceConfigV86(race_laps=3, circuit=CircuitProfile("V167 Test GP",5.0),
        weather=Weather(air_temp_c=22.0,track_temp_c=30.0), pit_lane_loss_s=18.0,
        pit_plans=tuple(PitPlanV86(2,c.car_id,"Soft") for c in cars))

def make_run(cars):
    track=TrackProfileV161(5000.0,[TrackSpeedPointV161(0,180),TrackSpeedPointV161(1250,180),
        TrackSpeedPointV161(2500,120),TrackSpeedPointV161(3750,120)])
    dynamics=[CarDynamicsV161(c.car_id,5,8,220,initial_speed_kmh=120) for c in cars]
    return simulate_motion_v161(track,dynamics,duration_s=2.0,dt_s=.1)

def test_v167_emits_18_car_kinematics_and_keeps_clocks_separate():
    cars=make_cars(); result=simulate_v86_time_step_v167(cars,make_config(cars),make_run(cars))
    assert len(result.race_result.final_standings)==18 and len(result.frames)==21
    assert all(len(frame.vehicles)==18 for frame in result.frames)
    assert result.motion_clock_status=="INDEPENDENT_PARAMETERIZED_MOTION_CLOCK"
    assert result.physics_coupling_status=="NO_CAUSAL_V86_FORCE_TYRE_OR_ENGINE_COUPLING"
    assert result.provenance=="SIMULATION_GENERATED"

def test_v167_acceleration_is_finite_difference_of_motion_speed():
    cars=make_cars(); result=simulate_v86_time_step_v167(cars,make_config(cars),make_run(cars)); cid=cars[0].car_id
    first,second=result.frames[:2]
    expected=((second.vehicles[cid].speed_kmh-first.vehicles[cid].speed_kmh)/3.6)/.1
    assert second.vehicles[cid].acceleration_mps2==pytest.approx(expected)

def test_v167_rejects_missing_car_in_any_frame():
    cars=make_cars(); run=make_run(cars)
    bad_frame=replace(run.frames[4],vehicles={k:v for k,v in run.frames[4].vehicles.items() if k!=cars[0].car_id})
    bad=replace(run,frames=run.frames[:4]+(bad_frame,)+run.frames[5:])
    with pytest.raises(ValueError,match="exact V86 car IDs"):
        simulate_v86_time_step_v167(cars,make_config(cars),bad)

def test_v167_rejects_non_monotonic_clock():
    cars=make_cars(); run=make_run(cars); bad_frame=replace(run.frames[3],timestamp_s=run.frames[2].timestamp_s)
    bad=replace(run,frames=run.frames[:3]+(bad_frame,)+run.frames[4:])
    with pytest.raises(ValueError,match="strictly increasing"):
        simulate_v86_time_step_v167(cars,make_config(cars),bad)

def make_wheel_audit_config(cars, widths=True):
    import math
    radius, count = 5000.0 / (2 * math.pi), 180
    points = tuple(TrackCentrelinePointV393(
        5000.0 * i / count,
        radius * math.cos(2 * math.pi * i / count),
        radius * math.sin(2 * math.pi * i / count),
        5.0 if widths else None, 5.0 if widths else None,
    ) for i in range(count))
    ids = {car.car_id for car in cars}
    return {
        "track": TrackGeometryV393(5000.0, points),
        "targets_by_car": {cid: (LateralTargetV377(0.0, 0.0),) for cid in ids},
        "max_lateral_speed_mps_by_car": {cid: 1.0 for cid in ids},
        "attacker_id": cars[0].car_id,
        "defender_id": cars[1].car_id,
        "vehicle_length_m_by_car": {cid: 4.5 for cid in ids},
        "vehicle_width_m_by_car": {cid: 2.0 for cid in ids},
        "wheelbase_m_by_car": {cars[0].car_id: 2.8, cars[1].car_id: 2.8},
        "axle_track_width_m_by_car": {cars[0].car_id: 1.6, cars[1].car_id: 1.6},
    }


def test_v167_runtime_exposes_four_wheel_track_audit_when_geometry_is_supplied():
    cars = make_cars()
    result = simulate_v86_time_step_v167(
        cars, make_config(cars), make_run(cars),
        wheel_audit_config=make_wheel_audit_config(cars),
    )
    assert result.wheel_track_audit_status == "PASS"
    assert result.wheel_track_audit is not None
    assert result.wheel_track_audit.accepted
    assert result.wheel_track_audit.checked_timestamps == len(result.frames)


def test_v167_runtime_does_not_pass_unknown_track_widths():
    cars = make_cars()
    result = simulate_v86_time_step_v167(
        cars, make_config(cars), make_run(cars),
        wheel_audit_config=make_wheel_audit_config(cars, widths=False),
    )
    assert result.wheel_track_audit_status == "NOT_ASSESSABLE_TRACK_WIDTHS_UNKNOWN"
    assert result.wheel_track_audit is not None
    assert not result.wheel_track_audit.accepted


def test_v167_runtime_rejects_incomplete_wheel_audit_configuration():
    cars = make_cars()
    with pytest.raises(ValueError, match="exactly the required"):
        simulate_v86_time_step_v167(
            cars, make_config(cars), make_run(cars),
            wheel_audit_config={"track": make_wheel_audit_config(cars)["track"]},
        )
