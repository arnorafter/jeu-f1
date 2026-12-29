import unittest
from V311.v177_v178_v183_reconciliation_v311 import (
    COMMON, CONTRACT, reconcile_v177_v178_v183, validate_reconciliation_v311,
)


class TestV311Reconciliation(unittest.TestCase):
    def test_three_common_circuits_and_six_features(self):
        self.assertEqual(set(COMMON), {"Canada", "Japan", "Austria"})
        self.assertTrue(all(len(v["V178"]) == 6 and len(v["V183_broad"]) == 6 for v in COMMON.values()))

    def test_canonical_broad_contract_is_explicit(self):
        self.assertEqual(CONTRACT["strong_medium_threshold_mps2"], 22.222222)
        self.assertEqual(CONTRACT["acceleration_out"]["post_corner_distance_m"], 250)
        self.assertEqual(CONTRACT["acceleration_out"]["mean_throttle_pct_min"], 60)
        self.assertEqual(CONTRACT["relaunch"]["post_corner_distance_m"], 120)
        self.assertEqual(CONTRACT["relaunch"]["mean_throttle_pct_min"], 95)

    def test_zero_v178_volume_is_not_divided_or_imputed(self):
        rows = [r for r in reconcile_v177_v178_v183()["rows"]
                if r["circuit"] == "Canada" and r["feature"] == "acceleration_out_corner"]
        self.assertEqual(rows[0]["v178_m"], 0.0)
        self.assertIsNone(rows[0]["delta_pct_vs_v178"])
        self.assertEqual(rows[0]["status"], "unreconciled")

    def test_known_mismatches_remain_visible(self):
        result = validate_reconciliation_v311()
        self.assertEqual(result["comparisons"], 18)
        self.assertGreater(result["unreconciled"], 0)
        self.assertFalse(result["promotion_allowed"])


if __name__ == "__main__":
    unittest.main()
