import json
import math
import unittest
from pathlib import Path
from V311.pilot_circuit_chrono_matrix_v311 import build_pilot_circuit_matrix_v311
from V312.pilot_contribution_audit_v312 import build_contribution_audit_v312

DATA = Path(__file__).with_name("pilot_contribution_audit_v312.json")

class PilotContributionAuditV312Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads(DATA.read_text(encoding="utf-8"))

    def test_exact_matrix_coverage_and_source_rebuild(self):
        report = self.report
        self.assertEqual(report["input"]["driver_count"], 18)
        self.assertEqual(report["input"]["gp_count"], 18)
        self.assertEqual(report["input"]["row_count"], 324)
        rebuilt = build_contribution_audit_v312(build_pilot_circuit_matrix_v311())
        self.assertEqual(rebuilt["driver_summary"], report["driver_summary"])
        self.assertEqual(rebuilt["circuit_summary"], report["circuit_summary"])

    def test_trait_totals_reconcile_to_all_324_rows(self):
        report = self.report
        total = sum(v["population_net_s"] for v in report["trait_summary"].values())
        self.assertTrue(math.isclose(total, report["total_matrix_delta_s"], rel_tol=0, abs_tol=1e-10))
        driver_total = sum(x["cumulative_delta_s"] for x in report["driver_summary"])
        self.assertTrue(math.isclose(driver_total, report["total_matrix_delta_s"], rel_tol=0, abs_tol=1e-10))

    def test_driver_totals_reconcile_to_v311_spread_and_extremes(self):
        report = self.report
        values = [x["cumulative_delta_s"] for x in report["driver_summary"]]
        self.assertEqual(report["best_driver"], "Jenson Button")
        self.assertEqual(report["worst_driver"], "Kimi Antonelli")
        self.assertTrue(math.isclose(max(values)-min(values), 7.65239775, rel_tol=0, abs_tol=1e-8))
        self.assertTrue(math.isclose(report["cumulative_spread_s"], max(values)-min(values), rel_tol=0, abs_tol=1e-10))

    def test_trait_ranges_are_not_misrepresented_as_additive(self):
        for item in self.report["trait_summary"].values():
            self.assertFalse(item["range_is_additive"])
            self.assertGreaterEqual(item["range_s"], 0)

    def test_no_recalibration_or_production_integration(self):
        report = self.report
        self.assertTrue(report["diagnostic_only"])
        self.assertFalse(report["coefficients_optimized"])
        self.assertFalse(report["production_engine_integrated"])
        self.assertEqual(report["invariants"]["event_probability"], 1.0)
        self.assertFalse(report["invariants"]["driver_affinity_applied"])
        self.assertFalse(report["invariants"]["extra_compensation_applied"])

if __name__ == "__main__":
    unittest.main()
