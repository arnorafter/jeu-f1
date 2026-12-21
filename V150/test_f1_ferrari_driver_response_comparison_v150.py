import json
import unittest

from V150.f1_ferrari_driver_response_comparison_v150 import (
    build_ferrari_driver_response_comparison_v150,
)


class FerrariDriverResponseComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_ferrari_driver_response_comparison_v150()

    def test_exactly_three_official_ferrari_profiles_with_twelve_attributes(self):
        print("V150_OFFICIAL_FERRARI_PROFILES=" + json.dumps(self.report["driver_profiles"], ensure_ascii=False))
        profiles = self.report["driver_profiles"]
        self.assertEqual(len(profiles), 3)
        self.assertTrue(all(p["team"] == "Ferrari" for p in profiles))
        self.assertTrue(all(len(p["attributes"]) == 12 for p in profiles))

    def test_all_drivers_face_identical_situations(self):
        self.assertEqual(len(self.report["decision_responses"]), 4)
        for scenario in self.report["decision_responses"]:
            self.assertEqual(len(scenario["responses"]), 3)
            self.assertEqual(
                {r["driver"] for r in scenario["responses"]},
                {p["driver"] for p in self.report["driver_profiles"]},
            )

    def test_no_unvalidated_seconds_conversion_or_production_change(self):
        self.assertFalse(self.report["chronometric_conversion"]["available"])
        self.assertTrue(self.report["chronometric_conversion"]["no_seconds_difference_claimed"])
        self.assertFalse(self.report["production_changes"])


if __name__ == "__main__":
    unittest.main()
