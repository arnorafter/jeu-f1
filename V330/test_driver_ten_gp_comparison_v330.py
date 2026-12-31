import unittest
from unittest.mock import patch
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V318.driver_chronometry_frozen_v318 import build_frozen_18x18_matrix_v318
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

    def test_rejects_duplicate_driver_gp_pair_even_when_row_count_is_180(self):
        matrix = build_frozen_18x18_matrix_v318()
        rows = list(matrix["rows"])
        rows[9] = dict(rows[0])
        malformed = {**matrix, "rows": rows}
        with patch("V330.driver_ten_gp_comparison_v330.build_frozen_18x18_matrix_v318", return_value=malformed):
            with self.assertRaisesRegex(RuntimeError, "each of 18 drivers exactly once"):
                run_driver_ten_gp_comparison_v330()

if __name__ == "__main__":
    unittest.main()
