import unittest

from V153.f1_full_grid_driver_chrono_experiment_v153 import (
    build_full_grid_driver_chrono_experiment_v153,
)


class FullGridDriverChronoExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_full_grid_driver_chrono_experiment_v153()

    def test_all_eighteen_official_drivers_run_under_identical_car_inputs(self):
        report = self.report
        rows = report["drivers"]
        self.assertEqual(len(rows), 18)
        self.assertEqual(len({row["driver"] for row in rows}), 18)
        self.assertTrue(report["controls"]["all_same_car_base_chrono"])
        self.assertTrue(all(len(row["lap_times_s"]) == 10 for row in rows))
        self.assertTrue(all(row["pit_stops"] == 1 for row in rows))

    def test_every_driver_uses_same_base_chrono_and_strategy(self):
        rows = self.report["drivers"]
        self.assertEqual(
            {row["same_car_base_chrono_s"] for row in rows},
            {74.9546706093293},
        )
        self.assertEqual(
            {row["elapsed_10_laps_s"] - sum(row["lap_times_s"]) for row in rows},
            {0.0},
        )
        self.assertTrue(all(row["rank"] in range(1, 19) for row in rows))

    def test_ranked_deltas_are_nonnegative_and_ordered(self):
        rows = self.report["drivers"]
        deltas = [row["delta_to_fastest_over_10_laps_s"] for row in rows]
        self.assertAlmostEqual(deltas[0], 0.0, places=9)
        self.assertEqual(deltas, sorted(deltas))
        self.assertTrue(all(delta >= -1e-9 for delta in deltas))

    def test_experiment_does_not_change_production_or_freeze_coefficients(self):
        self.assertEqual(self.report["calibration_status"], "EXPLORATORY_NOT_FROZEN")
        self.assertFalse(self.report["production_changes"])


if __name__ == "__main__":
    unittest.main()
