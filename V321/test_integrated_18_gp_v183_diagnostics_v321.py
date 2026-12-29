import unittest
from V321.integrated_18_gp_v183_diagnostics_v321 import build_v321_integrated_ledger, validate_v321_integrated_ledger

class V321Tests(unittest.TestCase):
    def test_calendar_and_cell_count(self):
        r=build_v321_integrated_ledger()
        self.assertEqual((r["summary"]["gp_count"],r["summary"]["gp_feature_cells"]),(18,108))
    def test_v183_is_explicitly_partial_and_exploratory(self):
        r=build_v321_integrated_ledger()
        s=r["summary"]
        self.assertEqual(s["v183_diagnostic_cells"],54)
        self.assertEqual(s["v183_missing_gp_cells"],54)
        self.assertEqual(s["production_measured_cells"],0)
    def test_no_game_physics_or_scores_changed(self):
        self.assertTrue(validate_v321_integrated_ledger())
        s=build_v321_integrated_ledger()["summary"]
        self.assertFalse(s["v183_strict_and_broad_are_production_inputs"])
        self.assertFalse(s["pilot_seconds_calculated"])
        self.assertFalse(s["coefficients_modified"])

if __name__ == "__main__":
    unittest.main()
