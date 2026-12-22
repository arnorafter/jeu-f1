import json
import unittest
from pathlib import Path

from V177.f1_event_based_six_features_v177 import audit_event_based_six_features_v177

MANIFEST = Path(__file__).with_name("event_based_six_features_v177.json")


class V177EventBasedSixFeatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.result = audit_event_based_six_features_v177(cls.data)

    def test_three_circuits_and_eighteen_reference_laps(self):
        self.assertEqual(self.result["circuits"], 3)
        self.assertEqual(self.result["laps"], 18)

    def test_braking_split_uses_measured_deceleration_and_separates_events(self):
        self.assertAlmostEqual(self.result["strong_medium_threshold_mps2"], 22.222222, places=6)
        self.assertGreater(self.result["strong_braking_mean_decel_mps2"], self.result["medium_braking_mean_decel_mps2"])

    def test_fast_and_slow_corner_speed_order_is_consistent(self):
        for c in self.data["circuits"]:
            self.assertGreater(c["category_summary"]["fast_corner"]["mean_speed_kmh"], c["category_summary"]["slow_corner"]["mean_speed_kmh"])

    def test_acceleration_out_corner_is_still_flagged_for_rework(self):
        self.assertTrue(self.result["acceleration_out_corner_needs_rework"])
        silverstone = next(c for c in self.data["circuits"] if c["circuit"] == "Silverstone")
        self.assertLess(silverstone["category_summary"]["acceleration_out_corner"]["distance_m"], 20.0)

    def test_no_game_scores_or_coefficients_are_inferred_or_modified(self):
        self.assertFalse(self.data["scope"]["game_scores_used"])
        self.assertFalse(self.data["governance"]["2024_drivers_used_as_game_drivers"])
        self.assertFalse(self.result["pilot_seconds_calculated"])
        self.assertFalse(self.result["coefficients_modified"])


if __name__ == "__main__":
    unittest.main()
