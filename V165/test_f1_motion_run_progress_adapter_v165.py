from f1_motion_run_progress_adapter_v165 import *
from V375.lateral_path_v375 import LateralControlPointV375, LateralPathProfileV375
from f1_time_step_motion_engine_v161 import (
    CarDynamicsV161, TrackProfileV161, TrackSpeedPointV161, simulate_motion_v161,
)


CAR_IDS = tuple(f"C{i:02}" for i in range(18))


def track():
    return TrackProfileV161(1000, [
        TrackSpeedPointV161(0, 180), TrackSpeedPointV161(250, 180),
        TrackSpeedPointV161(500, 100), TrackSpeedPointV161(750, 100),
    ])


def cars(initial_distance=0):
    return [CarDynamicsV161(
        cid, 5, 8, 220, initial_speed_kmh=120,
        initial_distance_m=initial_distance,
    ) for cid in CAR_IDS]


def test_v161_frames_become_complete_synchronized_v158_stream():
    run = simulate_motion_v161(track(), cars(), duration_s=1, dt_s=.1)
    result = record_motion_run_v165("Test GP", CAR_IDS, run)
    assert result.snapshot_count == 11
    assert result.tick_count == 11 * 18
    assert result.provenance == "SIMULATION_GENERATED"
    assert len(result.stream.ticks) == 198
    assert len({tick.timestamp_s for tick in result.stream.ticks}) == 11
    assert all(tick.car_id in CAR_IDS for tick in result.stream.ticks)


def test_lap_counter_advances_only_on_observed_distance_wrap():
    run = simulate_motion_v161(track(), cars(initial_distance=990), duration_s=1, dt_s=.1)
    result = record_motion_run_v165("Test GP", CAR_IDS, run)
    assert all(lap == 2 for lap in result.completed_laps_by_car.values())
    assert any(tick.lap == 2 and tick.distance_m < 100 for tick in result.stream.ticks)


def test_missing_car_in_frame_is_rejected():
    run = simulate_motion_v161(track(), cars(), duration_s=.2, dt_s=.1)
    frames = list(run.frames)
    from dataclasses import replace
    frames[1] = replace(frames[1], vehicles={k: v for k, v in frames[1].vehicles.items() if k != CAR_IDS[0]})
    bad = replace(run, frames=tuple(frames))
    try:
        record_motion_run_v165("Test GP", CAR_IDS, bad)
    except ValueError as exc:
        assert "18 known cars" in str(exc)
    else:
        raise AssertionError("Incomplete synchronized frame must be rejected")


def test_non_simulation_provenance_is_rejected():
    from dataclasses import replace
    run = simulate_motion_v161(track(), cars(), duration_s=.2, dt_s=.1)
    bad = replace(run, provenance="REAL_SYNCHRONIZED_TELEMETRY")
    try:
        record_motion_run_v165("Test GP", CAR_IDS, bad)
    except ValueError as exc:
        assert "simulation provenance" in str(exc)
    else:
        raise AssertionError("V165 must not relabel V161 output as real telemetry")


def test_empty_motion_run_is_rejected():
    from dataclasses import replace
    run = simulate_motion_v161(track(), cars(), duration_s=.2, dt_s=.1)
    bad = replace(run, frames=())
    try:
        record_motion_run_v165("Test GP", CAR_IDS, bad)
    except ValueError as exc:
        assert "empty motion run" in str(exc)
    else:
        raise AssertionError("Empty run must be rejected")



def test_signed_lateral_profiles_are_recorded_in_v158_v157_ticks():
    run = simulate_motion_v161(track(), cars(), duration_s=.2, dt_s=.1)
    profiles = {
        cid: LateralPathProfileV375.from_controls(
            [LateralControlPointV375(0.0, 1.25 if i % 2 == 0 else -1.25)],
            1000.0,
        )
        for i, cid in enumerate(CAR_IDS)
    }
    result = record_motion_run_v165(
        "Test GP", CAR_IDS, run, lateral_profiles_by_car=profiles
    )
    by_car = {cid: [t.lateral_offset_m for t in result.stream.ticks if t.car_id == cid]
              for cid in CAR_IDS}
    for i, cid in enumerate(CAR_IDS):
        expected = 1.25 if i % 2 == 0 else -1.25
        assert all(value == expected for value in by_car[cid])


def test_lateral_profiles_must_cover_all_18_cars():
    run = simulate_motion_v161(track(), cars(), duration_s=.2, dt_s=.1)
    one = LateralPathProfileV375.from_controls(
        [LateralControlPointV375(0.0, 0.0)], 1000.0
    )
    try:
        record_motion_run_v165(
            "Test GP", CAR_IDS, run,
            lateral_profiles_by_car={cid: one for cid in CAR_IDS[:-1]},
        )
    except ValueError as exc:
        assert "exactly the 18" in str(exc)
    else:
        raise AssertionError("Incomplete lateral profile mapping must be rejected")


def test_lateral_profile_length_must_match_motion_run():
    run = simulate_motion_v161(track(), cars(), duration_s=.2, dt_s=.1)
    wrong = LateralPathProfileV375.from_controls(
        [LateralControlPointV375(0.0, 0.0)], 900.0
    )
    try:
        record_motion_run_v165(
            "Test GP", CAR_IDS, run,
            lateral_profiles_by_car={cid: wrong for cid in CAR_IDS},
        )
    except ValueError as exc:
        assert "length must match" in str(exc)
    else:
        raise AssertionError("Mismatched lateral profile length must be rejected")
