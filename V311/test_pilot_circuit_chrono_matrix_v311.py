import json
import math
import unittest
from pathlib import Path
from V304.driver_chronometric_v2_v304 import COEFFICIENTS_V2, DRIVER_SCORES_V2
from V310.build_exposure_matrix_v310 import build_exposure_matrix_v310
from V311.pilot_circuit_chrono_matrix_v311 import build_pilot_circuit_matrix_v311

DATA = Path(__file__).with_name("pilot_circuit_chrono_matrix_v311.json")

class PilotCircuitChronoMatrixV311Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads(DATA.read_text(encoding="utf-8"))

    def test_exact_18_by_18_matrix_and_complete_pilot_cumulative_sums(self):
        report = self.report
        self.assertEqual(report["official_circuit_count"], 18)
        self.assertEqual(report["game_driver_count"], 18)
        self.assertEqual(report["pilot_circuit_row_count"], 324)
        self.assertEqual(len(report["pilot_circuit_chrono_matrix"]), 324)
        self.assertEqual(len(report["cumulative_by_pilot"]), 18)
        for driver in DRIVER_SCORES_V2:
            rows = [r for r in report["pilot_circuit_chrono_matrix"] if r["driver"] == driver]
            self.assertEqual(len(rows), 18)
            total = sum(r["gp_cumulative_delta_s"] for r in rows)
            saved = next(x["cumulative_gain_loss_s"] for x in report["cumulative_by_pilot"] if x["driver"] == driver)
            self.assertTrue(math.isclose(total, saved, rel_tol=0, abs_tol=1e-10))

    def test_user_method_constraints_are_applied_without_extra_compensation(self):
        method = self.report["method"]
        self.assertEqual(method["event_probability"], 1.0)
        self.assertFalse(method["driver_affinity_applied"])
        self.assertFalse(method["extra_compensation_applied"])
        self.assertFalse(method["average_or_mean_objective_used"])
        self.assertFalse(method["coefficient_sum_constraint_applied"])
        self.assertEqual(method["sign_convention"], "negative = gain; positive = loss")
        self.assertEqual(method["coefficients_v2"], COEFFICIENTS_V2)

    def test_higher_and_lower_notes_have_expected_gain_loss_signs(self):
        rows = self.report["pilot_circuit_chrono_matrix"]
        michael_fp = next(r for r in rows if r["driver"] == "Michael Schumacher" and r["game_gp"] == "Abu Dhabi")
        self.assertLess(michael_fp["trait_contributions_s"]["FP"], 0)
        charles_fm = next(r for r in rows if r["driver"] == "Charles Leclerc" and r["game_gp"] == "Abu Dhabi")
        self.assertGreater(charles_fm["trait_contributions_s"]["FM"], 0)
        self.assertEqual(self.report["best_pilot"]["driver"], "Jenson Button")
        self.assertEqual(self.report["worst_pilot"]["driver"], "Kimi Antonelli")

    def test_baseline_spread_is_reproducible_but_not_historical_v2_target(self):
        self.assertTrue(math.isclose(self.report["cumulative_range_s"], 7.65239775, rel_tol=0, abs_tol=1e-7))
        self.assertFalse(self.report["historical_v2_spread_0_199_reproduced"])
        self.assertFalse(self.report["historical_18x18_workbook_recovered"])
        self.assertFalse(self.report["coefficients_optimized"])
        self.assertFalse(self.report["production_engine_integrated"])

    def test_rebuild_uses_the_same_18_circuit_exposure_source(self):
        rebuilt = build_pilot_circuit_matrix_v311()
        self.assertEqual(rebuilt["pilot_circuit_row_count"], self.report["pilot_circuit_row_count"])
        self.assertTrue(math.isclose(rebuilt["cumulative_range_s"], self.report["cumulative_range_s"], rel_tol=0, abs_tol=1e-10))

if __name__ == "__main__":
    unittest.main()
