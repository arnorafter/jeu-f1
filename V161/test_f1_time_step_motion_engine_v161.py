from f1_time_step_motion_engine_v161 import *

def make_track():
    return TrackProfileV161(1000,[TrackSpeedPointV161(0,180),TrackSpeedPointV161(300,180),
        TrackSpeedPointV161(500,90),TrackSpeedPointV161(700,90),TrackSpeedPointV161(900,180)])

def make_cars():
    return [CarDynamicsV161(f"C{i:02}",5.0,8.0,220,initial_speed_kmh=80) for i in range(18)]

def test_common_clock_and_exact_grid():
    run=simulate_motion_v161(make_track(),make_cars(),duration_s=2.0,dt_s=0.1)
    assert len(run.frames)==21
    assert all(len(f.vehicles)==18 for f in run.frames)
    assert [f.timestamp_s for f in run.frames]==[round(i*.1,9) for i in range(21)]

def test_motion_is_monotonic_and_controls_bounded():
    run=simulate_motion_v161(make_track(),make_cars(),duration_s=5.0,dt_s=.05)
    for cid in run.frames[0].vehicles:
        rows=[f.vehicles[cid] for f in run.frames]
        assert all(b.distance_m>=a.distance_m for a,b in zip(rows,rows[1:]))
        assert all(0<=x.throttle_pct<=100 and 0<=x.brake_pct<=100 for x in rows)
        assert all(x.speed_kmh>=0 for x in rows)

def test_braking_response_to_slow_section():
    car=CarDynamicsV161("C00",5,8,220,initial_speed_kmh=150)
    run=simulate_motion_v161(make_track(),[car]+make_cars()[1:],duration_s=12,dt_s=.05)
    speeds=[f.vehicles["C00"].speed_kmh for f in run.frames]
    assert min(speeds)<150

def test_invalid_profile_rejected():
    try: TrackProfileV161(1000,[TrackSpeedPointV161(10,100),TrackSpeedPointV161(500,90),TrackSpeedPointV161(900,100)])
    except ValueError: pass
    else: raise AssertionError("profile without origin must be rejected")

def test_grid_must_be_exactly_18():
    try: simulate_motion_v161(make_track(),make_cars()[:17],duration_s=1)
    except ValueError: pass
    else: raise AssertionError("17 cars must be rejected")
