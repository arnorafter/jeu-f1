import unittest

from f1_runtime_progress_recorder_v158 import (
    RaceProgressRecorderV158, RuntimeCarStateV158, RuntimeSnapshotV158,
)

CAR_IDS = tuple(f"CAR-{i:02d}" for i in range(1, 19))


def snapshot(timestamp, distance_by_car=None, lap_by_car=None):
    distance_by_car = distance_by_car or {}
    lap_by_car = lap_by_car or {}
    return RuntimeSnapshotV158(timestamp, tuple(
        RuntimeCarStateV158(
            cid, lap_by_car.get(cid, 1), distance_by_car.get(cid, 1000.0),
            180.0, 80.0, 0.0, 0.5,
        ) for cid in CAR_IDS
    ))


class RuntimeProgressRecorderV158Tests(unittest.TestCase):
    def setUp(self):
        self.recorder = RaceProgressRecorderV158("Test Circuit", 5000.0, CAR_IDS)

    def test_records_complete_synchronized_18_car_snapshots(self):
        self.recorder.record_snapshot(snapshot(10.0, {cid: 1000.0 for cid in CAR_IDS}))
        self.recorder.record_snapshot(snapshot(10.2, {cid: 1100.0 for cid in CAR_IDS}))
        stream = self.recorder.build_stream()
        self.assertEqual(len(stream.ticks), 36)
        self.assertEqual(stream.provenance, "SIMULATION_GENERATED")

    def test_rejects_missing_car_without_partial_write(self):
        bad = RuntimeSnapshotV158(10.0, snapshot(10.0).cars[:-1])
        with self.assertRaises(ValueError):
            self.recorder.record_snapshot(bad)
        self.assertEqual(len(self.recorder._ticks), 0)

    def test_rejects_non_increasing_global_timestamp(self):
        self.recorder.record_snapshot(snapshot(10.0))
        with self.assertRaises(ValueError):
            self.recorder.record_snapshot(snapshot(10.0))

    def test_rejects_non_increasing_distance_within_car_lap(self):
        self.recorder.record_snapshot(snapshot(10.0, {cid: 1000.0 for cid in CAR_IDS}))
        self.recorder.record_snapshot(snapshot(10.2, {cid: 1100.0 for cid in CAR_IDS}))
        with self.assertRaises(ValueError):
            self.recorder.record_snapshot(snapshot(10.4, {cid: 1050.0 for cid in CAR_IDS}))

    def test_allows_per_car_lap_reset_and_lapped_field(self):
        first_lap = {cid: 1 for cid in CAR_IDS}
        next_lap = {cid: 1 for cid in CAR_IDS}
        next_lap["CAR-01"] = 2
        first_dist = {cid: 4900.0 for cid in CAR_IDS}
        next_dist = {cid: 4950.0 for cid in CAR_IDS}
        next_dist["CAR-01"] = 50.0
        self.recorder.record_snapshot(snapshot(10.0, first_dist, first_lap))
        self.recorder.record_snapshot(snapshot(10.2, next_dist, next_lap))
        stream = self.recorder.build_stream()
        car1 = [tick for tick in stream.ticks if tick.car_id == "CAR-01"]
        car2 = [tick for tick in stream.ticks if tick.car_id == "CAR-02"]
        self.assertEqual([tick.lap for tick in car1], [1, 2])
        self.assertEqual([tick.lap for tick in car2], [1, 1])

    def test_rejects_lap_skip_for_one_car(self):
        self.recorder.record_snapshot(snapshot(10.0, {cid: 4900.0 for cid in CAR_IDS}))
        laps = {cid: 1 for cid in CAR_IDS}
        laps["CAR-01"] = 3
        distances = {cid: 50.0 for cid in CAR_IDS}
        with self.assertRaises(ValueError):
            self.recorder.record_snapshot(snapshot(10.2, distances, laps))

    def test_rejects_lap_transition_without_distance_reset(self):
        self.recorder.record_snapshot(snapshot(10.0, {cid: 4900.0 for cid in CAR_IDS}))
        laps = {cid: 1 for cid in CAR_IDS}
        laps["CAR-01"] = 2
        distances = {cid: 100.0 for cid in CAR_IDS}
        distances["CAR-01"] = 4950.0
        with self.assertRaises(ValueError):
            self.recorder.record_snapshot(snapshot(10.2, distances, laps))

    def test_rejects_unknown_car_set(self):
        bad_ids = tuple(f"OTHER-{i:02d}" for i in range(1, 19))
        bad = RuntimeSnapshotV158(10.0, tuple(
            RuntimeCarStateV158(cid, 1, 1000.0, 180.0, 80.0, 0.0) for cid in bad_ids
        ))
        with self.assertRaises(ValueError):
            self.recorder.record_snapshot(bad)


if __name__ == "__main__":
    unittest.main()
