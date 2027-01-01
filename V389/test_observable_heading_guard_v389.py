import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V389.observable_heading_guard_v389 import audit_observable_oriented_duel_v389

IDS = tuple(f"C{i:02d}" for i in range(18))


def build_run(sample_count):
    streams = {}
    for i, cid in enumerate(IDS):
        streams[cid] = tuple(
            LateralMotionSampleV377(float(t), 100.0 + 5.0 * t + i * 30.0,
                                    180.0, -1.2 if i == 0 else 1.2 if i == 1 else 20.0)
            for t in range(sample_count)
        )
    return LateralMotionRunV377(5000.0, streams)


class ObservableHeadingGuardV389Tests(unittest.TestCase):
    def audit(self, run):
        return audit_observable_oriented_duel_v389(
            run, attacker_id="C00", defender_id="C01",
            vehicle_length_m_by_car={cid: 5.0 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
        )

    def test_single_sample_is_rejected_for_attacker(self):
        with self.assertRaisesRegex(ValueError, "at least two position samples"):
            self.audit(build_run(1))

    def test_two_samples_provide_a_finite_heading(self):
        result = self.audit(build_run(2))
        self.assertEqual(result.checked_timestamps, 2)

    def test_three_sample_stream_remains_supported(self):
        result = self.audit(build_run(3))
        self.assertEqual(result.checked_timestamps, 3)


if __name__ == "__main__":
    unittest.main()
