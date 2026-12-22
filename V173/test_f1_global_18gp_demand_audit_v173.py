import json
import unittest
from pathlib import Path

from V173.f1_global_18gp_demand_audit_v173 import audit_global_demand_v173

MANIFEST = Path(__file__).with_name("global_demand_manifest_v173.json")


class V173GlobalDemandAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.result = audit_global_demand_v173(cls.data)

    def test_exact_18_circuit_coverage_and_evidence_tiers(self):
        self.assertEqual(self.result["circuits"], 18)
        self.assertEqual(self.result["evidence_counts"], {
            "continuous": 13, "aggregate_only": 3, "none": 2
        })

    def test_season_total_uses_all_18_reference_lengths(self):
        self.assertEqual(self.result["reference_length_m"], 92268)

    def test_continuous_telemetry_distance_totals(self):
        t = self.result["continuous_telemetry"]
        self.assertAlmostEqual(t["brake_active_distance_m"], 10193.00837957, places=5)
        self.assertAlmostEqual(t["full_throttle_distance_m"], 26913.27259354, places=5)

    def test_geometry_estimates_remain_separate_from_measured_telemetry(self):
        g = self.result["all_18_geometry_estimates_only"]
        self.assertAlmostEqual(g["braking_estimate_m"], 42830.93337957, places=5)
        self.assertAlmostEqual(g["traction_estimate_m"], 37271.52909063, places=5)

    def test_aggregate_and_missing_rows_do_not_get_fabricated_distance(self):
        for c in self.data["circuits"]:
            if c["evidence"] != "continuous":
                self.assertIsNone(c["brake_active_distance_pct"])
                self.assertIsNone(c["full_throttle_distance_pct"])

    def test_no_direct_six_trait_scores_or_pilot_seconds_are_claimed(self):
        self.assertFalse(self.result["six_direct_pilot_scores_available"])
        self.assertFalse(self.result["pilot_seconds_calculated"])
        self.assertFalse(self.result["coefficients_optimized"])

    def test_no_speed_band_is_mislabeled_as_corner_exposure(self):
        self.assertIn("Speed bands are not relabeled as fast/slow corner exposure", " ".join(self.data["governance"]))


if __name__ == "__main__":
    unittest.main()
