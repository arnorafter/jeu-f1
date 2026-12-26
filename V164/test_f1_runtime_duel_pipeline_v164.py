import unittest

from V158.f1_runtime_progress_recorder_v158 import (
    RaceProgressRecorderV158, RuntimeCarStateV158, RuntimeSnapshotV158,
)
from V157.f1_race_progress_stream_v157 import ProgressStreamV157
from V92.f1_intralap_window_detector_v92 import PassWindowV92
from V155.f1_geometric_duel_resolution_v155 import (
    DriverDuelContextV155, PassingWindowGeometryV155,
)
from V164.f1_runtime_duel_pipeline_v164 import resolve_runtime_duels_v164

CAR_IDS = tuple(f"CAR-{i:02d}" for i in range(1, 19))
CIRCUIT = "V164 synthetic contract circuit"
WINDOW = PassWindowV92(CIRCUIT, "V164-W1", 1000.0, 0.8, 1.5, 0.1, True, "TEST_ONLY")
GEOMETRY = PassingWindowGeometryV155("V164-W1", 1000.0, 1060.0, 1.5)
CONTEXT = {cid: DriverDuelContextV155(cid, 75.0, 75.0) for cid in CAR_IDS}


def build_stream(attacker_speed_mps: float, provenance: str = "SIMULATION_GENERATED") -> ProgressStreamV157:
    recorder = RaceProgressRecorderV158(CIRCUIT, 5000.0, CAR_IDS, provenance)
    # A common clock and 18 complete rows per snapshot. Only the two duel cars
    # approach the window; the other 16 remain far behind it.
    for step in range(13):
        t = step * 0.2
        leader_distance = 980.0 + 50.0 * t
        attacker_distance = 970.0 + attacker_speed_mps * t
        rows = []
        for cid in CAR_IDS:
            if cid == "CAR-01":
                distance, speed = leader_distance, 180.0
            elif cid == "CAR-02":
                distance, speed = attacker_distance, attacker_speed_mps * 3.6
            else:
                distance, speed = 100.0 + 10.0 * t, 36.0
            rows.append(RuntimeCarStateV158(
                cid, 1, distance, speed, 70.0, 0.0, 0.5,
            ))
        recorder.record_snapshot(RuntimeSnapshotV158(t, tuple(rows)))
    return recorder.build_stream()


class RuntimeDuelPipelineV164Tests(unittest.TestCase):

    def test_rejects_unvalidated_window_in_production_mode(self):
        with self.assertRaisesRegex(ValueError, "empirical validation required"):
            resolve_runtime_duels_v164(
                CIRCUIT, build_stream(65.0), [WINDOW], [GEOMETRY], CONTEXT,
            )

    def test_rejects_estimated_catalogue_window(self):
        estimated = PassWindowV92(
            CIRCUIT, "ESTIMATED-W1", 1000.0, 0.8, 1.5, 0.1, True,
            "MODEL_ESTIMATE_NOT_EMPIRICAL",
        )
        with self.assertRaisesRegex(ValueError, "ESTIMATED-W1"):
            resolve_runtime_duels_v164(
                CIRCUIT, build_stream(65.0), [estimated], [GEOMETRY], CONTEXT,
            )

    def test_runtime_stream_confirms_measured_pass(self):
        stream = build_stream(65.0)
        result = resolve_runtime_duels_v164(
            CIRCUIT, stream, [WINDOW], [GEOMETRY], CONTEXT,
            allow_unvalidated_windows=True,
        )
        self.assertEqual(result.provenance, "SIMULATION_GENERATED")
        self.assertEqual(result.input_tick_count, 13 * 18)
        self.assertEqual(result.telemetry_sample_count, 13 * 18)
        self.assertEqual(len(result.detected_opportunities), 1)
        self.assertEqual(len(result.resolved_duels), 1)
        duel = result.resolved_duels[0]
        self.assertEqual((duel.attacker_car_id, duel.defender_car_id), ("CAR-02", "CAR-01"))
        self.assertEqual(duel.outcome, "PASS_COMPLETED")

    def test_runtime_stream_records_defended_position(self):
        stream = build_stream(40.0)
        result = resolve_runtime_duels_v164(
            CIRCUIT, stream, [WINDOW], [GEOMETRY], CONTEXT,
            allow_unvalidated_windows=True,
        )
        self.assertEqual(len(result.detected_opportunities), 1)
        self.assertEqual(len(result.resolved_duels), 1)
        self.assertEqual(result.resolved_duels[0].outcome, "DEFENDED")

    def test_no_v92_opportunity_means_no_v155_duel(self):
        narrow = PassWindowV92(
            CIRCUIT, "V164-W1", 1000.0, 0.8, 0.01, 0.1, True, "TEST_ONLY",
        )
        result = resolve_runtime_duels_v164(
            CIRCUIT, build_stream(65.0), [narrow], [GEOMETRY], CONTEXT,
            allow_unvalidated_windows=True,
        )
        self.assertEqual(result.detected_opportunities, ())
        self.assertEqual(result.resolved_duels, ())

    def test_rejects_mismatched_circuit_or_incomplete_driver_context(self):
        stream = build_stream(65.0)
        with self.assertRaisesRegex(ValueError, "circuit"):
            resolve_runtime_duels_v164("Other circuit", stream, [WINDOW], [GEOMETRY], CONTEXT)
        with self.assertRaisesRegex(ValueError, "exactly the 18"):
            resolve_runtime_duels_v164(CIRCUIT, stream, [WINDOW], [GEOMETRY], {})

    def test_rejects_missing_matching_v155_geometry(self):
        with self.assertRaisesRegex(ValueError, "no matching V155"):
            resolve_runtime_duels_v164(
                CIRCUIT, build_stream(65.0), [WINDOW], [], CONTEXT,
                allow_unvalidated_windows=True,
            )

    def test_preserves_real_telemetry_provenance(self):
        result = resolve_runtime_duels_v164(
            CIRCUIT, build_stream(65.0, "REAL_SYNCHRONIZED_TELEMETRY"),
            [WINDOW], [GEOMETRY], CONTEXT, allow_unvalidated_windows=True,
        )
        self.assertEqual(result.provenance, "REAL_SYNCHRONIZED_TELEMETRY")
        self.assertTrue(result.resolved_duels[0].evidence.startswith("REAL_SYNCHRONIZED_TELEMETRY"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
