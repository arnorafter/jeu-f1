import json, unittest
from pathlib import Path
from V184.audit_zandvoort_tumftm_alignment_v184 import audit_zandvoort_v184
ROOT = Path(__file__).resolve().parent.parent
class V184ZandvoortCenterlineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit_zandvoort_v184(ROOT / "V180/raw", ROOT / "V141/tumftm_track_centerlines_v141.json", ROOT / "V182/alignment_audit_v182_summary.json")
        print("V184_REPORT=" + json.dumps(cls.report, ensure_ascii=False))
    def test_six_original_gps_laps_are_compared_to_dense_centerline(self):
        self.assertEqual(self.report["circuit"], "Zandvoort")
        self.assertEqual(self.report["centerline_points"], 864)
        self.assertEqual(len(self.report["laps"]), 6)
        self.assertTrue(all(row["gps_samples"] >= 200 for row in self.report["laps"]))
    def test_no_scale_fitting_or_production_change(self):
        self.assertTrue(self.report["governance"]["no_scaling_applied"])
        self.assertFalse(self.report["governance"]["production_chronos_modified"])
        self.assertFalse(self.report["governance"]["production_coefficients_modified"])
        self.assertFalse(self.report["governance"]["sporting_rules_modified"])
    def test_measured_result_remains_conditional_not_promoted(self):
        self.assertEqual(self.report["status"], "conditional_layout_check")
        self.assertAlmostEqual(self.report["max_alignment_rmse_m"], 4.355, places=3)
        self.assertAlmostEqual(self.report["centerline_length_error_pct"], 1.35, places=3)
        committed = json.loads((ROOT / "V184/zandvoort_tumftm_alignment_v184.json").read_text(encoding="utf-8"))
        self.assertEqual(committed, self.report)
    def test_status_uses_same_v182_geometry_thresholds(self):
        self.assertIn(self.report["status"], ("pass", "conditional_layout_check", "reject"))
        if abs(self.report["centerline_length_error_pct"]) > 1.0:
            self.assertNotEqual(self.report["status"], "pass")
if __name__ == "__main__": unittest.main()
