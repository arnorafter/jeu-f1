import unittest
from V322.v183_authoritative_baseline_v322 import build_v322_baseline, validate_v322_baseline

class V322Tests(unittest.TestCase):
    def test_v183_is_authoritative(self):
        r = build_v322_baseline()
        self.assertEqual(r["authoritative_method"], "V183")
        self.assertEqual(r["selected_acceleration_definition"], "V183 broad")
        self.assertEqual(r["legacy_v177_v178_status"], "HISTORICAL_COMPARISON_ONLY")
    def test_japan_zero_is_replaced_by_v183_broad_observation(self):
        r = build_v322_baseline()
        self.assertEqual(r["japan_zero_guard"]["acceleration_out_m"], 3833.2)
        self.assertEqual(r["japan_zero_guard"]["acceleration_relaunch_m"], 4438.7)
        self.assertTrue(validate_v322_baseline(r))
    def test_coverage_is_not_fabricated_to_18_gps(self):
        r = build_v322_baseline()
        self.assertEqual(r["calendar_gp_count"], 18)
        self.assertEqual(r["v183_telemetry_circuit_count"], 9)
        self.assertEqual(r["uncovered_gp_count"], 9)
        self.assertTrue(r["no_imputation"])
    def test_no_game_scores_or_coefficients_are_changed(self):
        r = build_v322_baseline()
        self.assertTrue(r["no_pilot_seconds"])
        self.assertTrue(r["no_v4_coefficient_changes"])
        self.assertTrue(r["no_pilot_score_changes"])

if __name__ == "__main__":
    unittest.main()
