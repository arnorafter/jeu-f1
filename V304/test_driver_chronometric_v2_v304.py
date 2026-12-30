import unittest

from V304.driver_chronometric_v2_v304 import (
    CHRONO_TRAITS, COEFFICIENTS_V2, DRIVER_SCORES_V2,
    audit_driver_chronometric_v2_v304, calculate_driver_chrono_delta_v304,
)


class DriverChronometricV2V304Tests(unittest.TestCase):
    def test_exact_18_driver_dataset_and_525_point_totals(self):
        report = audit_driver_chronometric_v2_v304()
        self.assertEqual(report["driver_count"], 18)
        self.assertEqual(report["driver_score_total_each"], 525)
        self.assertEqual(report["driver_score_total_all"], 9450)
        self.assertTrue(report["reflexes_separate"])
        self.assertTrue(all(sum(row.values()) == 525 for row in DRIVER_SCORES_V2.values()))

    def test_v2_coefficients_are_exact_and_sum_to_009(self):
        self.assertEqual(tuple(COEFFICIENTS_V2), CHRONO_TRAITS)
        self.assertEqual(COEFFICIENTS_V2, {
            "FP": 0.001125, "FM": 0.000954, "VR": 0.000050,
            "VL": 0.002721, "AP": 0.002414, "AM": 0.001736,
        })
        self.assertAlmostEqual(sum(COEFFICIENTS_V2.values()), 0.009, places=12)
        self.assertEqual(audit_driver_chronometric_v2_v304()["status"],
                         "user_selected_working_baseline_not_finally_frozen")

    def test_neutral_75_is_zero_and_sign_convention_is_preserved(self):
        neutral = calculate_driver_chrono_delta_v304("George Russell")
        for trait in CHRONO_TRAITS:
            if DRIVER_SCORES_V2["George Russell"][trait] == 75:
                self.assertEqual(neutral["trait_contributions_s"][trait], 0.0)
        faster = calculate_driver_chrono_delta_v304("Michael Schumacher")
        self.assertLess(faster["chrono_delta_s"], 0)
        self.assertEqual(faster["sign_convention"], "negative_gain_positive_loss")
        slower = calculate_driver_chrono_delta_v304("Kimi Antonelli")
        self.assertGreater(slower["chrono_delta_s"], 0)

    def test_historical_18x18_optimization_benchmark_is_preserved_not_overclaimed(self):
        report = audit_driver_chronometric_v2_v304()
        self.assertEqual(report["historical_18x18_reference_driver_count"], 18)
        self.assertAlmostEqual(report["historical_v2_spread_s_per_gp"], 0.199)
        self.assertAlmostEqual(report["historical_v1_spread_s_per_gp"], 0.205)
        self.assertAlmostEqual(report["historical_v2_spread_improvement_pct"], 2.9268292683, places=8)
        self.assertFalse(report["historical_benchmark_reproduced_by_isolated_calculator"])

    def test_reflexes_do_not_enter_chrono_and_event_scaling_is_linear(self):
        one = calculate_driver_chrono_delta_v304("Michael Schumacher", 1)
        two = calculate_driver_chrono_delta_v304("Michael Schumacher", 2)
        self.assertFalse(one["reflexes_used"])
        self.assertEqual(set(one["trait_contributions_s"]), set(CHRONO_TRAITS))
        self.assertAlmostEqual(two["chrono_delta_s"], 2 * one["chrono_delta_s"], places=12)

    def test_invalid_driver_and_event_count_are_rejected(self):
        for driver, count in (("Unknown", 1), ("Michael Schumacher", 0),
                              ("Michael Schumacher", True), ("Michael Schumacher", 1.5)):
            with self.subTest(driver=driver, count=count):
                with self.assertRaises(ValueError):
                    calculate_driver_chrono_delta_v304(driver, count)


if __name__ == "__main__":
    unittest.main()
