import json, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
class V182_1AlignmentSummaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((ROOT / "V182/alignment_audit_v182_1_summary.json").read_text(encoding="utf-8"))
    def test_exact_v180_1_source_and_workbook_hash_are_recorded(self):
        self.assertIn("52168314566", self.report["sources"]["raw_telemetry"])
        self.assertEqual(self.report["sources"]["geometry_workbook_sha256"], "91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e")
    def test_twelve_geometry_circuits_ten_pass_two_reject_and_imola_excluded(self):
        summary = self.report["summary"]
        self.assertEqual(summary["circuits_with_detailed_geometry"], 12)
        self.assertEqual(summary["laps"], 72)
        self.assertEqual(summary["pass"], 10)
        self.assertEqual(summary["reject"], 2)
        self.assertEqual(summary["conditional_layout_check"], 0)
        self.assertEqual([x["circuit"] for x in self.report["exclusions"]], ["imola"])
    def test_monza_is_pass_but_abudhabi_and_zandvoort_are_not(self):
        by_name = {row["circuit"]: row for row in self.report["circuits"]}
        self.assertEqual(by_name["monza"]["status"], "pass")
        self.assertEqual(by_name["abu_dhabi"]["status"], "reject")
        self.assertEqual(by_name["zandvoort"]["status"], "reject")
    def test_all_geometry_passes_obey_alignment_and_coverage_gates(self):
        for row in self.report["circuits"]:
            if row["status"] == "pass":
                self.assertLess(row["max_alignment_rmse_m"], 10.0)
                self.assertGreaterEqual(row["min_centerline_coverage_pct"], 95.0)
                self.assertGreaterEqual(row["min_direction_consistency_pct"], 95.0)
if __name__ == "__main__": unittest.main()
