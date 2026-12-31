import unittest

from V350.rain_intensity_sensitivity_v350 import (
    INTENSITY_FACTORS,
    build_rain_intensity_sensitivity_v350,
)


class RainIntensitySensitivityV350Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = build_rain_intensity_sensitivity_v350(seed="V350-test")

    def test_matrix_covers_18_gps_four_profiles_and_144_comparisons(self):
        self.assertEqual(self.result["official_gp_count"], 18)
        self.assertEqual(self.result["profile_count"], 4)
        self.assertEqual(self.result["comparison_count"], 144)
        self.assertEqual(len(self.result["comparisons"]), 144)

    def test_intensity_factors_are_bounded_and_explicit(self):
        self.assertEqual(INTENSITY_FACTORS, {"low": 0.80, "reference": 1.00, "high": 1.10})
        for row in self.result["comparisons"]:
            self.assertIn(row["intensity_level"], ("low", "high"))
            self.assertTrue(row["rain_timing_unchanged"])
            self.assertTrue(row["temperature_timeline_unchanged"])

    def test_drying_track_is_a_zero_rain_control(self):
        rows = [row for row in self.result["comparisons"] if row["profile"] == "drying_track"]
        self.assertEqual(len(rows), 36)
        self.assertTrue(all(row["rain_intensity_changed_laps"] == 0 for row in rows))
        self.assertTrue(all(row["best_compound_change_laps"] == 0 for row in rows))

    def test_rain_profiles_have_intensity_sensitivity(self):
        rows = [row for row in self.result["comparisons"] if row["profile"] != "drying_track"]
        self.assertTrue(all(row["rain_intensity_changed_laps"] > 0 for row in rows))
        self.assertTrue(all(row["mean_abs_water_state_delta"] >= 0 for row in rows))
        self.assertTrue(any(row["mean_abs_water_state_delta"] > 0 for row in rows))

    def test_research_guardrails_are_preserved(self):
        self.assertTrue(self.result["research_only"])
        self.assertFalse(self.result["research_coefficients_promoted_to_game_rules"])
        self.assertFalse(self.result["approved_v255_windows_modified"])
        self.assertFalse(self.result["production_race_engine_modified"])
        self.assertFalse(self.result["race_chronometry_or_tyre_wear_calculated"])


if __name__ == "__main__":
    unittest.main()
