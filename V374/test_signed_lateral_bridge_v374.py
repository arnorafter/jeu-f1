import unittest

from f1_runtime_progress_recorder_v158 import (
    RaceProgressRecorderV158, RuntimeCarStateV158, RuntimeSnapshotV158,
)
from f1_race_progress_stream_v157 import to_v92_samples_v157


class SignedLateralOffsetBridgeV374Tests(unittest.TestCase):
    def setUp(self):
        self.ids = tuple(f"CAR-{i:02d}" for i in range(18))
        self.recorder = RaceProgressRecorderV158("Test Circuit", 5000.0, self.ids)

    def snapshot(self, timestamp, distance, offset):
        return RuntimeSnapshotV158(timestamp, tuple(
            RuntimeCarStateV158(
                car_id, 1, distance, 180.0, 70.0, 0.0, 0.5,
                offset if car_id == "CAR-00" else None,
            )
            for car_id in self.ids
        ))

    def test_signed_offset_survives_v158_v157_v92_adapter(self):
        self.recorder.record_snapshot(self.snapshot(10.0, 1000.0, -2.4))
        self.recorder.record_snapshot(self.snapshot(10.2, 1100.0, -2.1))
        samples = to_v92_samples_v157(self.recorder.build_stream())
        car = [sample for sample in samples if sample.car_id == "CAR-00"]
        self.assertEqual([sample.lateral_offset_m for sample in car], [-2.4, -2.1])
        self.assertTrue(all(sample.lateral_error_m == 0.5 for sample in car))

    def test_missing_signed_offset_remains_explicitly_unavailable(self):
        self.recorder.record_snapshot(self.snapshot(10.0, 1000.0, None))
        self.recorder.record_snapshot(self.snapshot(10.2, 1100.0, None))
        samples = to_v92_samples_v157(self.recorder.build_stream())
        self.assertTrue(all(sample.lateral_offset_m is None for sample in samples))

    def test_signed_offset_rejects_non_finite_values(self):
        with self.assertRaises(ValueError):
            self.recorder.record_snapshot(self.snapshot(10.0, 1000.0, float("nan")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
