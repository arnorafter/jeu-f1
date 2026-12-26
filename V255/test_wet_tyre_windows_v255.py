import unittest

from V132.f1_detailed_portion_chrono_v132 import load_detailed_portion_geometry_v132
from V255.wet_tyre_windows_v255 import (
    WetTyreWindowError, assess_tyre_windows_by_portion_v255,
    expand_segment_wetness_v255,
)


class WetTyreWindowsV255Tests(unittest.TestCase):
    def setUp(self):
        self.portions = load_detailed_portion_geometry_v132()["portions_by_gp"]["Abu Dhabi"]

    def test_humidity_result_is_not_misrepresented_as_final_without_temperature(self):
        result = assess_tyre_windows_by_portion_v255(
            "Abu Dhabi", [25] * len(self.portions)
        )
        self.assertFalse(result["tyre_temperature_assessed"])
        self.assertEqual(result["temperature_status"], "NOT_ASSESSED")
        self.assertFalse(result["final_tyre_choice_available"])
        self.assertIn("cold intermediate", result["temperature_policy"])

    def test_approved_optimal_windows_are_exact(self):
        result = assess_tyre_windows_by_portion_v255("Abu Dhabi", [10] * len(self.portions))
        self.assertEqual(result["recommended_compounds"], ["DRY"])
        self.assertEqual(result["transition_portion_count"], 0)
        self.assertEqual(result["tyre_windows"], {
            "DRY": [0, 20], "INTERMEDIATE": [30, 60], "WET": [70, 100],
        })

    def test_25_is_an_intentional_dry_intermediate_ambiguity(self):
        result = assess_tyre_windows_by_portion_v255("Abu Dhabi", [25] * len(self.portions))
        self.assertEqual(result["recommended_compounds"], ["DRY", "INTERMEDIATE"])
        self.assertEqual(result["decision_status"], "AMBIGUOUS")
        self.assertEqual(result["decision_margin_points"], 0)
        self.assertEqual(result["transition_portion_count"], len(self.portions))

    def test_65_is_an_intentional_intermediate_wet_ambiguity(self):
        result = assess_tyre_windows_by_portion_v255("Abu Dhabi", [65] * len(self.portions))
        self.assertEqual(result["recommended_compounds"], ["INTERMEDIATE", "WET"])
        self.assertEqual(result["decision_status"], "AMBIGUOUS")

    def test_continuous_values_are_valid_inside_open_transition_bands(self):
        for value, expected in ((20.5, "DRY"), (29.5, "INTERMEDIATE"),
                                (60.5, "INTERMEDIATE"), (69.5, "WET")):
            result = assess_tyre_windows_by_portion_v255(
                "Abu Dhabi", [value] * len(self.portions)
            )
            self.assertEqual(result["recommended_compounds"], [expected])
            self.assertEqual(result["transition_portion_count"], len(self.portions))

    def test_each_portion_can_have_a_different_wetness_level(self):
        values = [10 if i % 2 == 0 else 80 for i in range(len(self.portions))]
        result = assess_tyre_windows_by_portion_v255("Abu Dhabi", values)
        self.assertEqual(result["portion_count"], len(self.portions))
        self.assertTrue(all(row["track_wetness"] in (10, 80) for row in result["portions"]))
        self.assertEqual(result["transition_portion_count"], 0)

    def test_segment_values_expand_to_actual_portion_order(self):
        expanded = expand_segment_wetness_v255(
            "Abu Dhabi", {"straight": 10, "fast": 25, "medium": 50, "slow": 80}
        )
        self.assertEqual(len(expanded), len(self.portions))
        result = assess_tyre_windows_by_portion_v255("Abu Dhabi", expanded)
        self.assertEqual(result["portion_count"], len(self.portions))
        self.assertGreater(result["transition_portion_count"], 0)

    def test_rejects_missing_portions_and_invalid_values(self):
        with self.assertRaisesRegex(WetTyreWindowError, "exactly"):
            assess_tyre_windows_by_portion_v255("Abu Dhabi", [25])
        with self.assertRaises(WetTyreWindowError):
            assess_tyre_windows_by_portion_v255("Abu Dhabi", [101] * len(self.portions))
        with self.assertRaises(WetTyreWindowError):
            expand_segment_wetness_v255("Abu Dhabi", {"straight": 0, "fast": 0, "medium": 0, "slow": 101})


if __name__ == "__main__":
    unittest.main()
