"""Tests for V377 time-based lateral motion."""
import unittest

from V161.f1_time_step_motion_engine_v161 import (
    CarDynamicsV161, MotionFrameV161, MotionRunV161, MotionStateV161,
)
from V377.lateral_motion_v377 import LateralTargetV377, evolve_lateral_motion_v377


def sample_run():
    ids = tuple(f"C{i:02d}" for i in range(18))
    frames = []
    for k in range(5):
        vehicles = {
            cid: MotionStateV161(cid, 100.0 + k * 5, 180.0, 50.0, 0.0, 0.0)
            for cid in ids
        }
        frames.append(MotionFrameV161(k * 0.5, vehicles))
    return ids, MotionRunV161(tuple(frames), 5000.0, 0.5)


class V377Tests(unittest.TestCase):
    def test_rate_limited_motion_and_signed_targets(self):
        ids, run = sample_run()
        targets = {cid: (LateralTargetV377(0.0, 0.0),
                         LateralTargetV377(2.0, 2.0 if cid == "C00" else -1.0))
                   for cid in ids}
        speeds = {cid: 1.0 for cid in ids}
        result = evolve_lateral_motion_v377(run, targets, speeds)
        rows = result.samples_by_car["C00"]
        self.assertEqual([x.lateral_offset_m for x in rows], [0.0, 0.5, 1.0, 1.5, 2.0])
        self.assertEqual(result.samples_by_car["C01"][-1].lateral_offset_m, -1.0)
        for car_rows in result.samples_by_car.values():
            for a, b in zip(car_rows, car_rows[1:]):
                self.assertLessEqual(abs(b.lateral_offset_m-a.lateral_offset_m), 0.5000001)

    def test_rejects_missing_car_inputs(self):
        ids, run = sample_run()
        targets = {cid: (LateralTargetV377(0.0, 0.0),) for cid in ids[:-1]}
        speeds = {cid: 1.0 for cid in ids}
        with self.assertRaises(ValueError):
            evolve_lateral_motion_v377(run, targets, speeds)

    def test_rejects_target_timeline_starting_too_late(self):
        ids, run = sample_run()
        targets = {cid: (LateralTargetV377(0.5, 0.0),) for cid in ids}
        speeds = {cid: 1.0 for cid in ids}
        with self.assertRaises(ValueError):
            evolve_lateral_motion_v377(run, targets, speeds)

    def test_rejects_invalid_speed_limit(self):
        ids, run = sample_run()
        targets = {cid: (LateralTargetV377(0.0, 0.0),) for cid in ids}
        speeds = {cid: 1.0 for cid in ids}
        speeds["C00"] = 0.0
        with self.assertRaises(ValueError):
            evolve_lateral_motion_v377(run, targets, speeds)


if __name__ == "__main__":
    unittest.main()
