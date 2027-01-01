"""V451 tests: real V161 time-step input to the four-wheel track audit."""
import math
import unittest

from V161.f1_time_step_motion_engine_v161 import (
    CarDynamicsV161, TrackProfileV161, TrackSpeedPointV161, simulate_motion_v161,
)
from V377.lateral_motion_v377 import LateralTargetV377
from V393.track_frame_duel_geometry_v393 import TrackCentrelinePointV393, TrackGeometryV393
from V451.time_step_four_wheel_runtime_adapter_v451 import audit_time_step_four_wheel_limits_v451

IDS = tuple(f"C{i:02d}" for i in range(18))


def make_track(widths=True):
    radius, count = 100.0, 360
    length = 2 * math.pi * radius
    points = tuple(TrackCentrelinePointV393(
        length * i / count,
        radius * math.cos(2 * math.pi * i / count),
        radius * math.sin(2 * math.pi * i / count),
        5.0 if widths else None, 5.0 if widths else None,
    ) for i in range(count))
    return TrackGeometryV393(length, points)


def make_motion(track):
    speed_track = TrackProfileV161(track.circuit_length_m, [
        TrackSpeedPointV161(0, 180), TrackSpeedPointV161(200, 180),
        TrackSpeedPointV161(400, 180), TrackSpeedPointV161(600, 180),
    ])
    cars = [CarDynamicsV161(cid, 5, 8, 220, initial_speed_kmh=120,
                            initial_distance_m=100 + i * 12)
            for i, cid in enumerate(IDS)]
    return simulate_motion_v161(speed_track, cars, duration_s=2.0, dt_s=0.1)


def args(track, motion):
    targets = {cid: (LateralTargetV377(0.0, 0.0),) for cid in IDS}
    return dict(
        motion_run=motion, track=track, targets_by_car=targets,
        max_lateral_speed_mps_by_car={cid: 1.0 for cid in IDS},
        attacker_id="C00", defender_id="C01",
        vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
        vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
        wheelbase_m_by_car={"C00": 2.8, "C01": 2.8},
        axle_track_width_m_by_car={"C00": 1.6, "C01": 1.6},
    )


class V451RuntimeWheelAdapterTests(unittest.TestCase):
    def test_consumes_synchronized_time_step_motion_and_audits_four_wheels(self):
        track = make_track()
        motion = make_motion(track)
        result = audit_time_step_four_wheel_limits_v451(**args(track, motion))
        self.assertEqual(result.status, "PASS")
        self.assertTrue(result.accepted)
        self.assertEqual(result.checked_timestamps, len(motion.frames))
        self.assertEqual(result.wheel_audit.checked_car_frames, len(motion.frames) * 2)
        self.assertTrue(all(len(frame.wheels) == 4 for frame in result.wheel_audit.frames))

    def test_unknown_track_width_is_not_a_pass(self):
        track = make_track(widths=False)
        motion = make_motion(track)
        result = audit_time_step_four_wheel_limits_v451(**args(track, motion))
        self.assertEqual(result.status, "NOT_ASSESSABLE_TRACK_WIDTHS_UNKNOWN")
        self.assertFalse(result.accepted)
        self.assertIsNone(result.wheel_audit)

    def test_missing_dimensions_for_one_duel_car_are_rejected(self):
        track = make_track()
        motion = make_motion(track)
        call = args(track, motion)
        call["wheelbase_m_by_car"] = {"C00": 2.8}
        with self.assertRaisesRegex(ValueError, "both duel cars"):
            audit_time_step_four_wheel_limits_v451(**call)

    def test_motion_track_length_mismatch_is_rejected(self):
        track = make_track()
        motion = make_motion(track)
        wrong = TrackGeometryV393(track.circuit_length_m + 10, track.points)
        with self.assertRaisesRegex(ValueError, "lengths must match"):
            audit_time_step_four_wheel_limits_v451(**args(wrong, motion))


if __name__ == "__main__":
    unittest.main(verbosity=2)
