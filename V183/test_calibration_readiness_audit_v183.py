import json, unittest
from pathlib import Path
from V183.calibration_readiness_audit_v183 import build_readiness_audit_v183
ROOT = Path(__file__).resolve().parent.parent
class V183CalibrationReadinessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def load(path): return json.loads((ROOT / path).read_text(encoding="utf-8"))
        cls.report = build_readiness_audit_v183(load("V130/base_chrono_reference_v130.json"), load("V181/quality_audit_v181_summary.json"), load("V182/alignment_audit_v182_summary.json"))
    def test_exact_18_circuit_inventory_is_preserved_in_official_order(self):
        self.assertEqual(self.report["summary"]["official_circuits"], 18)
        expected = list(json.loads((ROOT / "V130/base_chrono_reference_v130.json").read_text())["circuits"])
        self.assertEqual([row["circuit"] for row in self.report["circuits"]], expected)
        self.assertTrue(self.report["governance"]["all_18_official_circuits_retained"])
    def test_only_both_quality_and_geometry_passes_are_candidates(self):
        summary = self.report["summary"]
        self.assertEqual(summary["raw_data_pass"], 12)
        self.assertEqual(summary["geometry_pass"], 9)
        self.assertEqual(summary["empirical_calibration_candidates"], 9)
        self.assertEqual(summary["candidate_reference_laps"], 54)
        for row in self.report["circuits"]:
            self.assertEqual(row["eligible_for_empirical_calibration"], row["raw_telemetry_status"] == "pass" and row["geometry_status"] == "pass")
    def test_geometry_rejections_and_missing_data_are_not_silently_promoted(self):
        by_name = {row["circuit"]: row for row in self.report["circuits"]}
        self.assertEqual(by_name["Abu Dhabi"]["geometry_status"], "reject")
        self.assertEqual(by_name["Zandvoort"]["geometry_status"], "reject")
        self.assertEqual(by_name["Imola"]["geometry_status"], "not_assessed_insufficient_geometry")
        self.assertEqual(by_name["Hockenheim"]["raw_telemetry_status"], "no_2024_qualifying_raw_data")
        self.assertEqual(by_name["Nürburgring"]["raw_telemetry_status"], "no_2024_qualifying_raw_data")
        self.assertFalse(by_name["Hockenheim"]["eligible_for_empirical_calibration"])
        self.assertFalse(by_name["Nürburgring"]["eligible_for_empirical_calibration"])
    def test_committed_summary_matches_recomputed_audit(self):
        committed = json.loads((ROOT / "V183/calibration_readiness_audit_v183_summary.json").read_text(encoding="utf-8"))
        self.assertEqual(committed, self.report)
    def test_audit_does_not_change_production_or_sporting_rules(self):
        for key in ("chrono_anchors_modified", "production_coefficients_modified", "sporting_rules_modified", "game_simulation_started"): self.assertFalse(self.report["governance"][key])
if __name__ == "__main__": unittest.main()
