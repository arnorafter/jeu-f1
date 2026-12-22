import json
import unittest
from pathlib import Path

from V176.f1_synchronized_overlays_v176 import audit_synchronized_overlays_v176

MANIFEST = Path(__file__).with_name("synchronized_overlays_v176.json")


class V176SynchronizedOverlayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.result = audit_synchronized_overlays_v176(cls.data)

    def test_three_circuits_and_eighteen_reference_laps(self):
        self.assertEqual(self.result["circuits"], 3)
        self.assertEqual(self.result["laps"], 18)

    def test_gps_alignment_and_car_data_coverage(self):
        self.assertLess(self.result["max_alignment_rmse_m"], 10.0)
        self.assertGreater(self.result["mean_telemetry_coverage_pct"], 94.0)

    def test_medium_braking_geometry_proxy_is_rejected(self):
        self.assertTrue(self.result["medium_braking_proxy_mismatch_confirmed"])
        for c in self.data["circuits"][:2]:
            m = c["category_summary"]["medium_braking"]
            self.assertLess(m["brake_active_pct_of_time"], 10.0)
            self.assertGreater(m["full_throttle_pct_of_time"], 80.0)

    def test_2024_samples_are_not_game_pilot_scores(self):
        self.assertFalse(self.data["scope"]["game_driver_scores_used"])
        self.assertFalse(self.data["conclusion"]["no_2024_driver_used_as_game_driver"])

    def test_no_game_seconds_or_coefficients_are_changed(self):
        self.assertTrue(self.result["pilot_seconds_calculated"] is False)
        self.assertFalse(self.result["game_coefficients_modified"])
        self.assertTrue(self.data["conclusion"]["no_game_coefficients_or_rules_modified"])


if __name__ == "__main__":
    unittest.main()
