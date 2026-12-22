import unittest

from f1_runtime_progress_recorder_v158 import (
    RaceProgressRecorderV158, RuntimeCarStateV158, RuntimeSnapshotV158,
)
from f1_race_progress_stream_v157 import to_v92_samples_v157
from f1_intralap_window_detector_v92 import PassWindowV92, detect_window_crossings_v92
from f1_geometric_duel_resolution_v155 import (
    DriverDuelContextV155, PassingWindowGeometryV155, resolve_geometric_duels_v155,
)

CAR_IDS = tuple(f"CAR-{i:02d}" for i in range(1, 19))
ENTRY_M = 1000.0
EXIT_M = 1060.0


def run_scenario(overtake: bool):
    recorder = RaceProgressRecorderV158("Circuit test", 5000.0, CAR_IDS,
                                        provenance="SIMULATION_GENERATED")
    t = 8.0
    while t <= 14.000001:
        rows = []
        for car_id in CAR_IDS:
            if car_id == "CAR-01":
                distance = 900.0 + 30.0 * (t - 8.0)
                speed = 108.0
            elif car_id == "CAR-02":
                entry_time = 8.0 + (ENTRY_M - 870.0) / 30.0
                if overtake and t > entry_time:
                    distance = ENTRY_M + 70.0 * (t - entry_time)
                    speed = 252.0
                else:
                    distance = 870.0 + 30.0 * (t - 8.0)
                    speed = 108.0
            else:
                distance = 100.0 + 5.0 * (t - 8.0)
                speed = 18.0
            rows.append(RuntimeCarStateV158(
                car_id, 1, distance, speed, 80.0, 0.0, 0.5
            ))
        recorder.record_snapshot(RuntimeSnapshotV158(round(t, 3), tuple(rows)))
        t += 0.25

    stream = recorder.build_stream()
    samples = to_v92_samples_v157(stream)
    opportunity = PassWindowV92(
        "Circuit test", "TEST-01", ENTRY_M, 0.8, 1.2, 0.15,
        True, "MODEL_ESTIMATE_NOT_EMPIRICAL",
    )
    detected = detect_window_crossings_v92(
        "Circuit test", samples, [opportunity], race_laps=1
    )
    geometry = PassingWindowGeometryV155("TEST-01", ENTRY_M, EXIT_M, 1.2)
    contexts = {
        car_id: DriverDuelContextV155(car_id, 80.0, 70.0)
        for car_id in CAR_IDS
    }
    resolved = resolve_geometric_duels_v155(
        "Circuit test", samples, [geometry], contexts, race_laps=1,
        source=stream.provenance,
    )
    return stream, detected, resolved


class EndToEndDuelIntegrationV159Tests(unittest.TestCase):
    def test_recorder_to_v92_to_v155_confirms_geometric_pass(self):
        stream, detected, resolved = run_scenario(overtake=True)
        self.assertEqual(stream.provenance, "SIMULATION_GENERATED")
        self.assertEqual(len(detected), 1)
        self.assertEqual((detected[0].attacker_car_id, detected[0].defender_car_id),
                         ("CAR-02", "CAR-01"))
        self.assertEqual(len(resolved), 1)
        self.assertEqual(resolved[0].outcome, "PASS_COMPLETED")
        self.assertGreater(resolved[0].exit_order_gap_s, 0)

    def test_recorder_to_v155_keeps_defended_position(self):
        _, detected, resolved = run_scenario(overtake=False)
        self.assertEqual(len(detected), 1)
        self.assertEqual(len(resolved), 1)
        self.assertEqual(resolved[0].outcome, "DEFENDED")
        self.assertLessEqual(resolved[0].exit_order_gap_s, 0)


if __name__ == "__main__":
    unittest.main()
