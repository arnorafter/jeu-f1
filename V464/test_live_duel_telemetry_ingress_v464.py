import unittest

from V155.f1_geometric_duel_resolution_v155 import (
    DriverDuelContextV155, PassingWindowGeometryV155,
)
from V158.f1_runtime_progress_recorder_v158 import (
    RuntimeCarStateV158, RuntimeSnapshotV158,
)
from V464.live_duel_telemetry_ingress_v464 import LiveDuelTelemetryIngressV464

CAR_IDS = tuple(f"CAR-{i:02d}" for i in range(1, 19))


class V464LiveDuelTelemetryIngressTests(unittest.TestCase):
    def make_ingress(self, provenance="SIMULATION_GENERATED"):
        published = []
        ingress = LiveDuelTelemetryIngressV464(
            "SESSION-1", "Circuit test", 5000.0, CAR_IDS,
            (PassingWindowGeometryV155("W1", 1000.0, 1060.0, 1.2),),
            {car: DriverDuelContextV155(car, 80.0, 70.0) for car in CAR_IDS},
            lambda sid, results: published.append((sid, tuple(results))) or {"accepted": len(results)},
            provenance=provenance,
        )
        return ingress, published

    def add_snapshots(self, ingress, overtake):
        for step in range(32):
            timestamp = 8.0 + 0.25 * step
            rows = []
            for car in CAR_IDS:
                if car == "CAR-01":
                    distance = 900 + 30 * (timestamp - 8)
                    speed = 108
                elif car == "CAR-02":
                    if overtake and timestamp > 8 + (1000 - 870) / 30:
                        distance = 1000 + 70 * (timestamp - (8 + (1000 - 870) / 30))
                        speed = 252
                    else:
                        distance = 870 + 30 * (timestamp - 8)
                        speed = 108
                else:
                    distance = 100 + 5 * (timestamp - 8)
                    speed = 18
                rows.append(RuntimeCarStateV158(car, 1, distance, speed, 80, 0, 0.5))
            ingress.record_snapshot(RuntimeSnapshotV158(timestamp, tuple(rows)))

    def test_explicit_synchronized_feed_publishes_completed_pass(self):
        ingress, published = self.make_ingress()
        self.add_snapshots(ingress, True)
        result = ingress.resolve_and_publish(race_laps=1)
        self.assertEqual(result["duels_resolved"], 1)
        self.assertEqual(result["signals_validated"], 1)
        self.assertEqual(published[0][1][0].outcome, "PASS_COMPLETED")

    def test_explicit_synchronized_feed_publishes_defence(self):
        ingress, published = self.make_ingress()
        self.add_snapshots(ingress, False)
        result = ingress.resolve_and_publish(race_laps=1)
        self.assertEqual(result["duels_resolved"], 1)
        self.assertEqual(published[0][1][0].outcome, "DEFENDED")

    def test_accepts_sparse_snapshot_of_active_cars(self):
        ingress, _ = self.make_ingress()
        rows = tuple(RuntimeCarStateV158(car, 1, 100, 100, 80, 0) for car in CAR_IDS[:2])
        ingress.record_snapshot(RuntimeSnapshotV158(1.0, rows))
        self.assertEqual(len(ingress.recorder.build_stream().ticks), 2)

    def test_rejects_unknown_car_in_snapshot(self):
        ingress, _ = self.make_ingress()
        rows = (RuntimeCarStateV158("UNKNOWN", 1, 100, 100, 80, 0),)
        with self.assertRaises(ValueError):
            ingress.record_snapshot(RuntimeSnapshotV158(1.0, rows))

    def test_real_provenance_is_preserved(self):
        ingress, _ = self.make_ingress("REAL_SYNCHRONIZED_TELEMETRY")
        self.add_snapshots(ingress, False)
        self.assertEqual(ingress.resolve_and_publish(race_laps=1)["provenance"],
                         "REAL_SYNCHRONIZED_TELEMETRY")


if __name__ == "__main__":
    unittest.main()
