import json
import unittest
from pathlib import Path

from V178.f1_seven_circuit_event_validation_v178 import audit_seven_circuit_event_validation_v178

MANIFEST = Path(__file__).with_name("seven_circuit_event_validation_v178.json")


class V178SevenCircuitValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.result = audit_seven_circuit_event_validation_v178(cls.data)

    def test_seven_circuits_and_42_reference_laps(self):
        self.assertEqual(self.result["circuits"], 7)
        self.assertEqual(self.result["laps"], 42)
        self.assertEqual(sum(len(c["selected_laps"]) for c in self.data["circuits"]), 42)

    def test_all_included_circuits_pass_alignment_and_coverage_gates(self):
        self.assertLess(self.result["max_alignment_rmse_m"], 10.0)
        self.assertGreater(self.result["min_mean_coverage_pct"], 97.0)

    def test_all_laps_have_traceable_raw_source_metadata(self):
        for c in self.data["circuits"]:
            self.assertEqual(len(c["selected_laps"]), 6)
            self.assertTrue(c["source_files"])
            self.assertEqual(c["geometry_source"], "TUMFTM centreline")
            for lap in c["selected_laps"]:
                self.assertGreaterEqual(lap["gps_samples"], 250)
                self.assertGreaterEqual(lap["car_samples"], 240)
                self.assertGreater(lap["coverage_pct"], 94.0)

    def test_fixed_braking_threshold_generalizes_without_retuning(self):
        self.assertAlmostEqual(self.result["strong_medium_threshold_mps2"], 22.222222, places=6)
        for c in self.data["circuits"]:
            self.assertGreater(c["category_summary"]["strong_braking"]["mean_deceleration_mps2"], c["category_summary"]["medium_braking"]["mean_deceleration_mps2"])

    def test_fast_slow_corner_speed_order_is_consistent(self):
        for c in self.data["circuits"]:
            self.assertGreater(c["category_summary"]["fast_corner"]["mean_speed_kmh"], c["category_summary"]["slow_corner"]["mean_speed_kmh"])

    def test_family_imbalance_is_reported_but_not_applied(self):
        self.assertAlmostEqual(self.result["family_1_share_pct"], 23.55, places=2)
        self.assertAlmostEqual(self.result["family_2_share_pct"], 76.45, places=2)
        self.assertFalse(self.result["family_normalization_applied"])

    def test_no_game_scores_or_coefficients_are_changed(self):
        self.assertFalse(self.data["scope"]["game_scores_used"])
        self.assertFalse(self.data["governance"]["2024_drivers_used_as_game_drivers"])
        self.assertFalse(self.result["pilot_seconds_calculated"])
        self.assertFalse(self.result["coefficients_modified"])


if __name__ == "__main__":
    unittest.main()
