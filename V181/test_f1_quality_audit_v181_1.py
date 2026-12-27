import json, unittest
from pathlib import Path
from V181.audit_openf1_raw_quality_v181 import audit
ROOT = Path(__file__).resolve().parent.parent
class V181_1QualityAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.computed = audit(ROOT / "V180/raw")
        cls.committed = json.loads((ROOT / "V181/quality_audit_v181_1_summary.json").read_text(encoding="utf-8"))
    def test_exact_v180_1_raw_artifact_has_13_circuits_and_78_valid_laps(self):
        self.assertEqual(self.computed["summary"]["circuits"], 13)
        self.assertEqual(self.computed["summary"]["laps"], 78)
        self.assertEqual(self.computed["summary"]["valid_laps"], 78)
    def test_v181_1_compact_summary_matches_raw_recomputation(self):
        self.assertEqual(self.computed["summary"], self.committed["summary"])
        fields = ("circuit", "laps", "valid_laps", "car_data_samples", "location_samples", "mean_car_coverage_pct", "mean_location_coverage_pct")
        for computed, committed in zip(self.computed["circuits_detail"], self.committed["circuits_detail"]):
            for field in fields:
                self.assertEqual(computed[field], committed[field], (computed["circuit"], field))
    def test_minimum_stream_coverage_remains_above_gate(self):
        self.assertGreaterEqual(self.computed["summary"]["min_car_coverage_pct"], 94.0)
        self.assertGreaterEqual(self.computed["summary"]["min_location_coverage_pct"], 94.0)
if __name__ == "__main__": unittest.main()
