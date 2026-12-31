import unittest
from V349.drainage_sensitivity_v349 import (
    DRAINAGE_LEVELS, DrainageSensitivityErrorV349, build_drainage_sensitivity_v349,
)

class DrainageSensitivityV349Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = build_drainage_sensitivity_v349(seed=3492026)

    def test_compares_low_and_high_against_reference_for_all_profiles(self):
        self.assertEqual(self.result["comparison_count"], 144)
        self.assertEqual(self.result["official_gp_count"], 18)
        self.assertEqual(self.result["profile_count"], 4)
        self.assertEqual(self.result["drainage_levels"], DRAINAGE_LEVELS)
        self.assertEqual({r["drainage_level"] for r in self.result["comparisons"]}, {"low", "high"})

    def test_every_comparison_uses_full_official_race_distance(self):
        for row in self.result["comparisons"]:
            self.assertGreaterEqual(row["lap_count"], 40)
            self.assertLessEqual(row["lap_count"], 75)
            self.assertTrue(row["retained_water_state_unchanged"])

    def test_effective_water_and_rank_change_metrics_are_bounded(self):
        for row in self.result["comparisons"]:
            self.assertGreaterEqual(row["mean_abs_effective_water_delta"], 0)
            self.assertGreaterEqual(row["best_compound_change_laps"], 0)
            self.assertLessEqual(row["best_compound_change_laps"], row["lap_count"])
            self.assertLessEqual(row["full_compound_order_change_laps"], row["lap_count"])

    def test_profile_summaries_cover_all_18_gps_for_both_sensitivity_levels(self):
        for level in ("low", "high"):
            summaries = self.result["sensitivity_summaries"][level]["profile_summaries"]
            self.assertEqual(set(summaries), {"brief_shower", "persistent_rain", "heavy_rain", "drying_track"})
            self.assertTrue(all(row["gp_comparison_count"] == 18 for row in summaries.values()))

    def test_research_guardrails_are_preserved(self):
        self.assertTrue(self.result["research_only"])
        self.assertFalse(self.result["research_coefficients_promoted_to_game_rules"])
        self.assertFalse(self.result["approved_v255_windows_modified"])
        self.assertFalse(self.result["production_race_engine_modified"])
        self.assertFalse(self.result["race_chronometry_or_tyre_wear_calculated"])

if __name__ == "__main__":
    unittest.main()
