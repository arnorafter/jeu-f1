import unittest
from V323.authoritative_18_gp_six_feature_ledger_v323 import build_v323_ledger, validate_v323_ledger

class V323Tests(unittest.TestCase):
    def test_complete_18_gp_calendar_with_partial_real_coverage(self):
        r = build_v323_ledger()
        self.assertEqual(r["summary"]["total_cells"], 108)
        self.assertEqual(r["summary"]["v183_reference_cells"], 54)
        self.assertEqual(r["summary"]["telemetry_missing_cells"], 54)
        self.assertTrue(validate_v323_ledger(r))
    def test_japan_uses_v183_broad_not_v178_zero(self):
        r = build_v323_ledger()
        row = next(x for x in r["rows"] if x["gp"] == "Japon" and x["feature"] == "acceleration_out_corner_m")
        self.assertEqual(row["authoritative_reference_distance_m"], 3833.2)
        self.assertEqual(row["authoritative_method"], "V183")
    def test_missing_gp_values_are_null_not_zero_or_geometry(self):
        r = build_v323_ledger()
        missing = [x for x in r["rows"] if x["authoritative_reference_distance_m"] is None]
        self.assertEqual(len(missing), 54)
        self.assertTrue(all(x["coverage_status"] == "TELEMETRY_NOT_AVAILABLE" for x in missing))
    def test_strict_is_kept_separate(self):
        r = build_v323_ledger()
        self.assertTrue(r["summary"]["strict_is_diagnostic_only"])

if __name__ == "__main__":
    unittest.main()
