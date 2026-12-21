import unittest

from V154.f1_driver_response_decomposition_v154 import (
    build_driver_response_decomposition_v154,
)


class DriverResponseDecompositionV154Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_driver_response_decomposition_v154()

    def test_all_eighteen_drivers_have_complete_ten_lap_records(self):
        report = self.report
        rows = report["drivers"]
        self.assertEqual(len(rows), 18)
        self.assertEqual(len({row["driver"] for row in rows}), 18)
        self.assertEqual(report["sample"]["total_driver_laps"], 180)
        for row in rows:
            self.assertEqual(len(row["lap_times_s"]), 10)
            self.assertAlmostEqual(
                row["elapsed_10_laps_s"], sum(row["lap_times_s"]), places=5
            )
            self.assertEqual(row["pit_stops"], 1)

    def test_decision_modes_and_physical_observations_are_complete(self):
        for row in self.report["drivers"]:
            self.assertEqual(sum(row["driving_mode_laps"].values()), 10)
            self.assertGreaterEqual(row["tyre_wear_delta"], 0.0)
            self.assertGreater(row["final_weighted_engine_health"], 0.0)
            self.assertGreaterEqual(row["mean_position_before_lap"], 1.0)
            self.assertLessEqual(row["mean_position_before_lap"], 18.0)

    def test_rank_and_gap_are_ordered_and_nonnegative(self):
        rows = self.report["drivers"]
        self.assertEqual([row["rank"] for row in rows], list(range(1, 19)))
        gaps = [row["delta_to_fastest_over_10_laps_s"] for row in rows]
        self.assertEqual(gaps, sorted(gaps))
        self.assertAlmostEqual(gaps[0], 0.0, places=6)
        self.assertTrue(all(gap >= 0.0 for gap in gaps))

    def test_report_is_diagnostic_only_and_does_not_change_frozen_rules(self):
        self.assertEqual(self.report["calibration_status"], "EXPLORATORY_NOT_FROZEN")
        self.assertFalse(self.report["production_changes"])
        self.assertFalse(self.report["frozen_rules_changed"])


if __name__ == "__main__":
    unittest.main()
