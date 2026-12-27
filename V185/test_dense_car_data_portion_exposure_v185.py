import unittest
from pathlib import Path
from V185.dense_car_data_portion_exposure_v185 import build_dense_car_data_portion_exposure_v185
ROOT = Path(__file__).resolve().parent.parent
EXPECTED = {"Mexique", "Canada", "Brésil", "Australie", "Monza", "Espagne", "Autriche", "Japon", "États-Unis", "Chine"}
class V185DenseCarDataPortionExposureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_dense_car_data_portion_exposure_v185(ROOT / "V180/raw")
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
    def test_production_physics_and_rules_remain_unchanged(self):
        governance = self.report["governance"]
        self.assertFalse(governance["production_chronos_modified"])
        self.assertFalse(governance["v132_provisional_speeds_replaced"])
        self.assertFalse(governance["production_coefficients_modified"])
        self.assertFalse(governance["sporting_rules_modified"])
        self.assertFalse(governance["game_simulation_started"])
if __name__ == "__main__": unittest.main()
