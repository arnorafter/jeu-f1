import unittest

from f1_runtime_progress_recorder_v158 import (
    RaceProgressRecorderV158, RuntimeCarStateV158, RuntimeSnapshotV158,
)


CAR_IDS = tuple(f"CAR-{i:02d}" for i in range(1, 19))


def snapshot(lap, timestamp, distance):
    return RuntimeSnapshotV158(
        lap, timestamp,
        tuple(RuntimeCarStateV158(cid, distance, 180.0, 80.0, 0.0, 0.5) for cid in CAR_IDS),
    )


class RuntimeProgressRecorderV158Tests(unittest.TestCase):
    def setUp(self):
        self.recorder = RaceProgressRecorderV158("Test Circuit", 5000.0, CAR_IDS)

    def test_records_only_complete_synchronized_18_car_snapshots(self):
        self.recorder.record_snapshot(snapshot(1, 10.0, 1000.0))
        self.recorder.record_snapshot(snapshot(1, 10.2, 1100.0))
        stream = self.recorder.build_stream()
        self.assertEqual(len(stream.ticks), 36)
        self.assertEqual(stream.provenance, "SIMULATION_GENERATED")

    def test_rejects_missing_car_without_partial_write(self):
        bad = RuntimeSnapshotV158(1, 10.0, snapshot(1, 10.0, 1000.0).cars[:-1])
        with self.assertRaises(ValueError):
            self.recorder.record_snapshot(bad)
        self.assertEqual(len(self.recorder._ticks), 0)

    def test_rejects_duplicate_or_non_increasing_global_timestamp(self):
        self.recorder.record_snapshot(snapshot(1, 10.0, 1000.0))
        with self.assertRaises(ValueError):
            self.recorder.record_snapshot(snapshot(1, 10.0, 1100.0))

    def test_rejects_non_increasing_distance_within_lap(self):
        self.recorder.record_snapshot(snapshot(1, 10.0, 1000.0))
        with self.assertRaises(ValueError):
            self.recorder.record_snapshot(snapshot(1, 10.2, 900.0))

    def test_allows_new_lap_distance_reset(self):
        self.recorder.record_snapshot(snapshot(1, 10.0, 4900.0))
        self.recorder.record_snapshot(snapshot(2, 10.2, 50.0))
        self.assertEqual(len(self.recorder.build_stream().ticks), 36)

    def test_rejects_lap_skip(self):
        self.recorder.record_snapshot(snapshot(1, 10.0, 4900.0))
        with self.assertRaises(ValueError):
            self.recorder.record_snapshot(snapshot(3, 10.2, 50.0))

    def test_rejects_unknown_car_set(self):
        bad_ids = tuple(f"OTHER-{i:02d}" for i in range(1, 19))
        recorder = RaceProgressRecorderV158("Test Circuit", 5000.0, CAR_IDS)
        bad = RuntimeSnapshotV158(1, 10.0, tuple(
            RuntimeCarStateV158(cid, 1000.0, 180.0, 80.0, 0.0) for cid in bad_ids
        ))
        with self.assertRaises(ValueError):
            recorder.record_snapshot(bad)


if __name__ == "__main__":
    unittest.main()
