import unittest
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V330.driver_ten_gp_comparison_v330 import (
    DEFAULT_TEN_GPS, run_driver_ten_gp_comparison_v330,
)

class DriverTenGpComparisonV330Tests(unittest.TestCase):
    def test_exact_18_by_10_comparison_and_decomposition(self):
        report = run_driver_ten_gp_comparison_v330()
        self.assertEqual(report["gp_count"], 10)
        self.assertEqual(report["driver_count"], 18)
        self.assertEqual(report["driver_gp_row_count"], 180)
        self.assertEqual(report["gps"], list(OFFICIAL_GPS[:10]))
        self.assertEqual(report["comparison_type"], "deterministic_per_lap_chronometry_not_full_race_classification")
        self.assertEqual(len(report["ranking"]), 18)
        for row in report["ranking"]:
            self.assertAlmostEqual(
                row["cumulative_driver_delta_s"],
                row["chronometry_component_s"] + row["affinity_component_s"],
                places=10,
            )
    def test_rejects_non_ten_or_duplicate_gp_lists(self):
        with self.assertRaises(ValueError):
            run_driver_ten_gp_comparison_v330(OFFICIAL_GPS[:9])
        with self.assertRaises(ValueError):
            run_driver_ten_gp_comparison_v330((OFFICIAL_GPS[0],) * 10)

if __name__ == "__main__":
    unittest.main()
