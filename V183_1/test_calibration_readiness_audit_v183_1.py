import json, unittest
from pathlib import Path
from V183_1.calibration_readiness_audit_v183_1 import build_readiness_audit_v183_1
ROOT = Path(__file__).resolve().parent.parent
class V183_1CalibrationReadinessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def load(path): return json.loads((ROOT / path).read_text(encoding="utf-8"))
        cls.report = build_readiness_audit_v183_1(load("V130/base_chrono_reference_v130.json"), load("V181/quality_audit_v181_1_summary.json"), load("V182/alignment_audit_v182_1_summary.json"))
    def test_exact_18_circuit_inventory_is_preserved_in_official_order(self):
        self.assertEqual(self.report["summary"]["official_circuits"], 18)
        expected = list(json.loads((ROOT / "V130/base_chrono_reference_v130.json").read_text())["circuits"])
        self.assertEqual([row["circuit"] for row in self.report["circuits"]], expected)
        self.assertTrue(self.report["governance"]["all_18_official_circuits_retained"])
    def test_exact_v180_1_data_and_monza_are_included(self):
        summary = self.report["summary"]
        self.assertEqual(summary["raw_data_pass"], 13)
        self.assertEqual(summary["geometry_pass"], 10)
        self.assertEqual(summary["empirical_calibration_candidates"], 10)
        self.assertEqual(summary["candidate_reference_laps"], 60)
        by_name = {row["circuit"]: row for row in self.report["circuits"]}
        self.assertTrue(by_name["Monza"]["eligible_for_empirical_calibration"])
        self.assertEqual(by_name["Brazil"]["raw_valid_laps"], 6)
        self.assertEqual(by_name["Canada"]["raw_valid_laps"], 6)
    def test_geometry_rejections_and_missing_data_are_not_promoted(self):
        by_name = {row["circuit"]: row for row in self.report["circuits"]}
        self.assertEqual(by_name["Abu Dhabi"]["geometry_status"], "reject")
        self.assertEqual(by_name["Zandvoort"]["geometry_status"], "reject")
        self.assertEqual(by_name["Imola"]["geometry_status"], "not_assessed_insufficient_geometry")
        self.assertEqual(by_name["Hockenheim"]["raw_telemetry_status"], "no_2024_qualifying_raw_data")
        self.assertEqual(by_name["Nürburgring"]["raw_telemetry_status"], "no_2024_qualifying_raw_data")
    def test_committed_summary_matches_recomputed_audit(self):
        committed = json.loads((ROOT / "V183_1/calibration_readiness_audit_v183_1_summary.json").read_text(encoding="utf-8"))
        self.assertEqual(committed, self.report)
    def test_v180_1_inventory_has_13_targets_and_78_exact_dry_laps(self):
        inventory = json.loads((ROOT / "V180/telemetry_inventory_v180_20261227_run52168314566.json").read_text(encoding="utf-8"))
        self.assertEqual(inventory["target_count"], 13)
        self.assertEqual(len(inventory["circuits"]), 13)
        self.assertEqual(sum(len(row["selected_laps"]) for row in inventory["circuits"]), 78)
        for circuit in inventory["circuits"]:
            self.assertEqual(len(circuit["selected_laps"]), 6)
            self.assertEqual(len({lap["driver_number_2024_sample"] for lap in circuit["selected_laps"]}), 6)
            self.assertTrue(all(lap["dry_lap_reference_v140"] for lap in circuit["selected_laps"]))
    def test_audit_does_not_change_production_or_sporting_rules(self):
        for key in ("chrono_anchors_modified", "production_coefficients_modified", "sporting_rules_modified", "game_simulation_started"): self.assertFalse(self.report["governance"][key])
if __name__ == "__main__": unittest.main()
