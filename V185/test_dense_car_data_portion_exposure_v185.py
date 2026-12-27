import json, unittest
from pathlib import Path
from V185.dense_car_data_portion_exposure_v185 import build_dense_car_data_portion_exposure_v185
ROOT = Path(__file__).resolve().parent.parent
EXPECTED = {"Mexico", "Canada", "Brazil", "Australia", "Monza", "Espagne", "Autriche", "Japon", "États-Unis", "Chine"}
class V185DenseCarDataPortionExposureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_dense_car_data_portion_exposure_v185(ROOT / "V180/raw")
        print("V185_SUMMARY=" + json.dumps(cls.report["summary"], ensure_ascii=False))
        output = ROOT / "V185/dense_car_data_portion_exposure_v185.json"
        output.write_text(json.dumps(cls.report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        for circuit in cls.report["circuits"]:
            print("V185_CIRCUIT=" + json.dumps({key: circuit[key] for key in ("circuit", "minimum_effective_coverage_pct", "median_effective_coverage_pct", "laps_passing_94pct_effective_coverage", "dense_mapping_status")}, ensure_ascii=False))
    def test_ten_v183_1_candidates_and_sixty_exact_laps_are_processed(self):
        self.assertEqual(self.report["summary"]["circuits_processed"], 10)
        self.assertEqual(self.report["summary"]["selected_laps_processed"], 60)
        self.assertEqual({row["circuit"] for row in self.report["circuits"]}, EXPECTED)
    def test_every_lap_conserves_allocated_and_excluded_elapsed_time(self):
        for circuit in self.report["circuits"]:
            self.assertEqual(circuit["selected_lap_count"], 6)
            for lap in circuit["laps"]:
                self.assertTrue(lap["time_conserved"])
                self.assertGreaterEqual(lap["effective_coverage_pct"], 0.0)
                self.assertLessEqual(lap["effective_coverage_pct"], 100.0)
                self.assertGreater(lap["portion_count_with_exposure"], 0)
    def test_rigid_alignment_and_physical_portion_coverage_are_reported(self):
        for circuit in self.report["circuits"]:
            self.assertGreater(circuit["track_point_count"], 800)
            self.assertGreater(circuit["portion_count"], 10)
            self.assertGreater(circuit["median_effective_coverage_pct"], 0.0)
            for lap in circuit["laps"]:
                self.assertLess(lap["max_alignment_rmse_m"], 10.0)
                self.assertGreaterEqual(lap["centerline_coverage_pct"], 95.0)
                self.assertGreaterEqual(lap["direction_consistency_pct"], 95.0)
    def test_out_of_range_raw_pedal_sample_is_quarantined_not_clipped(self):
        self.assertEqual(self.report["summary"]["invalid_pedal_samples_excluded"], 1)
        canada = next(row for row in self.report["circuits"] if row["circuit"] == "Canada")
        lap = next(row for row in canada["laps"] if row["lap_ref"] == "driver_63_lap_19")
        self.assertEqual(lap["invalid_pedal_sample_count"], 1)
        self.assertEqual(lap["invalid_pedal_samples"][0]["brake"], 104.0)
        self.assertEqual(lap["invalid_pedal_samples"][0]["throttle"], 104.0)
        self.assertEqual(lap["valid_car_data_samples"], lap["car_data_samples"] - 1)
    def test_committed_summary_matches_full_report_and_portion_coverage(self):
        summary = json.loads((ROOT / "V185/dense_car_data_portion_exposure_v185_summary.json").read_text(encoding="utf-8"))
        self.assertEqual(summary["summary"], self.report["summary"])
        self.assertTrue(summary["data_quality"]["all_elapsed_time_conserved"])
        self.assertEqual(summary["data_quality"]["portions_with_6_of_6_laps"], 717)
        self.assertEqual(summary["data_quality"]["portions_with_5_of_6_laps"], 23)
        self.assertEqual(summary["data_quality"]["minimum_lap_count_per_portion"], 5)
        for compact, full in zip(summary["circuits"], self.report["circuits"]):
            self.assertEqual(compact["circuit"], full["circuit"])
            counts = [row["lap_count"] for row in full["aggregated_portion_exposures"]]
            self.assertEqual(compact["portions_with_6_of_6_laps"], counts.count(6))
            self.assertEqual(compact["portions_with_5_of_6_laps"], counts.count(5))
            self.assertEqual(compact["max_projection_error_m"], max(lap["max_projection_error_m"] for lap in full["laps"]))
    def test_production_physics_and_rules_remain_unchanged(self):
        governance = self.report["governance"]
        self.assertFalse(governance["production_chronos_modified"])
        self.assertFalse(governance["v132_provisional_speeds_replaced"])
        self.assertFalse(governance["production_coefficients_modified"])
        self.assertFalse(governance["sporting_rules_modified"])
        self.assertFalse(governance["game_simulation_started"])
if __name__ == "__main__": unittest.main()
