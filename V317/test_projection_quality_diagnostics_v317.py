import unittest

from V317.projection_quality_diagnostics_v317 import diagnose_projection


class ProjectionQualityDiagnosticsTests(unittest.TestCase):
    def test_clean_full_lap_projection(self):
        result = diagnose_projection(
            [0, 250, 500, 750, 1000],
            [1, 2, 1, 2, 1],
            1000,
        )
        self.assertEqual(result["plateau_count"], 0)
        self.assertEqual(result["backward_step_count"], 0)
        self.assertEqual(result["lap_distance_coverage_pct"], 100.0)
        self.assertEqual(result["flags"], [])
        self.assertTrue(result["diagnostic_only"])

    def test_plateaus_and_low_coverage_are_flagged(self):
        result = diagnose_projection(
            [100, 100, 100, 250, 400],
            [2, 2, 2, 2, 2],
            1000,
        )
        self.assertEqual(result["plateau_count"], 2)
        self.assertIn("projection_plateaus", result["flags"])
        self.assertIn("low_lap_distance_coverage", result["flags"])

    def test_backward_and_large_steps_are_reported_not_repaired(self):
        result = diagnose_projection(
            [0, 100, 80, 600],
            [1, 1, 1, 1],
            1000,
        )
        self.assertEqual(result["backward_step_count"], 1)
        self.assertEqual(result["large_step_count"], 1)
        self.assertFalse(result["progression_non_decreasing"])

    def test_invalid_inputs_fail_closed(self):
        with self.assertRaises(ValueError):
            diagnose_projection([0, 1], [1], 1000)
        with self.assertRaises(ValueError):
            diagnose_projection([0, float("nan")], [1, 1], 1000)


if __name__ == "__main__":
    unittest.main()
