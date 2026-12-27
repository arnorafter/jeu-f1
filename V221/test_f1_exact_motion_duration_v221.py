import pytest

from f1_time_step_motion_engine_v161 import (
    CarDynamicsV161,
    TrackProfileV161,
    TrackSpeedPointV161,
)
from f1_exact_motion_duration_v221 import simulate_exact_motion_v221


def track():
    return TrackProfileV161(1000, [
        TrackSpeedPointV161(0, 180),
        TrackSpeedPointV161(300, 180),
        TrackSpeedPointV161(500, 90),
        TrackSpeedPointV161(700, 90),
        TrackSpeedPointV161(900, 180),
    ])


def cars():
    return [CarDynamicsV161(f"CAR-{i:02d}", 5, 8, 220, initial_speed_kmh=80)
            for i in range(1, 19)]


def test_v221_returns_the_exact_requested_horizon_and_all_18_cars():
    result = simulate_exact_motion_v221(track(), cars(), duration_s=2.0, dt_s=0.1)
    assert len(result.frames) == 21
    assert result.frames[0].timestamp_s == 0.0
    assert result.frames[-1].timestamp_s == 2.0
    assert all(len(frame.vehicles) == 18 for frame in result.frames)


@pytest.mark.parametrize("duration,dt", [
    (1.01, 0.1),
    (1.0, 0.3),
    (0.0, 0.1),
    (True, 0.1),
])
def test_v221_rejects_invalid_or_truncated_horizons(duration, dt):
    with pytest.raises(ValueError, match="V221"):
        simulate_exact_motion_v221(track(), cars(), duration_s=duration, dt_s=dt)


def test_v221_rejects_incomplete_grid_before_running_solver():
    with pytest.raises(ValueError, match="exactly 18"):
        simulate_exact_motion_v221(track(), cars()[:17], duration_s=1.0, dt_s=0.1)
