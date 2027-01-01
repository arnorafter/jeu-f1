import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V390.midpoint_swept_duel_v390 import audit_midpoint_swept_duel_v390

IDS = tuple(f"C{i:02d}" for i in range(18))


def make_run(a, b):
    times = (0.0, 2.0)
    streams = {}
    for i, cid in enumerate(IDS):
        positions = a if cid == "C00" else b if cid == "C01" else ((500+i*20, 0), (510+i*20, 0))
        streams[cid] = tuple(
            LateralMotionSampleV377(t, x, 180.0, y)
            for t, (x, y) in zip(times, positions)
        )
    return LateralMotionRunV377(5000.0, streams)


class MidpointSweptDuelV390Tests(unittest.TestCase):
    def audit(self, run):
        return audit_midpoint_swept_duel_v390(
            run, attacker_id="C00", defender_id="C01",
            vehicle_length_m_by_car={cid: 5.0 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
        )

    def test_detects_crossing_between_clear_source_timestamps(self):
        run = make_run(((100, -1.2), (110, -1.2)), ((110, -1.2), (100, -1.2)))
        result = self.audit(run)
        self.assertEqual(result.source_timestamp_count, 2)
        self.assertEqual(result.screened_timestamp_count, 3)
        self.assertEqual(len(result.audit.overlaps), 1)
        self.assertEqual(result.audit.overlaps[0].timestamp_s, 1.0)

    def test_parallel_side_by_side_trajectory_remains_clear(self):
        run = make_run(((100, -1.2), (110, -1.2)), ((100, 1.2), (110, 1.2)))
        self.assertEqual(self.audit(run).audit.overlaps, ())

    def test_rejects_unsynchronized_streams(self):
        run = make_run(((100, -1.2), (110, -1.2)), ((100, 1.2), (110, 1.2)))
        streams = dict(run.samples_by_car)
        streams["C01"] = (streams["C01"][0], LateralMotionSampleV377(3.0, 110, 180, 1.2))
        with self.assertRaisesRegex(ValueError, "synchronized"):
            self.audit(LateralMotionRunV377(5000.0, streams))

    def test_rejects_single_timestamp(self):
        run = make_run(((100, -1.2), (110, -1.2)), ((100, 1.2), (110, 1.2)))
        streams = {cid: rows[:1] for cid, rows in run.samples_by_car.items()}
        with self.assertRaisesRegex(ValueError, "at least two"):
            self.audit(LateralMotionRunV377(5000.0, streams))


if __name__ == "__main__":
    unittest.main()
