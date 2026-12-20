import unittest

from V134.f1_calibration_evidence_audit_v134 import build_calibration_evidence_audit_v134


class V134CalibrationEvidenceAuditTests(unittest.TestCase):
    def test_telemetry_coverage_is_distinguished_by_source_quality(self):
        report = build_calibration_evidence_audit_v134()
        coverage = report["coverage"]
        self.assertEqual(report["audit_version"], "V134")
        self.assertEqual(coverage["game_circuit_count"], 18)
        self.assertEqual(coverage["telemetry_circuit_count"], 16)
        self.assertEqual(coverage["raw_car_data_circuit_count"], 13)
        self.assertEqual(coverage["aggregated_only_circuit_count"], 3)
        self.assertEqual(coverage["continuous_telemetry_missing_circuit_count"], 2)
        self.assertEqual(set(coverage["continuous_telemetry_missing_circuits"]), {"Hockenheim", "Nürburgring"})

    def test_weak_geometry_telemetry_correlations_are_not_treated_as_calibration(self):
        report = build_calibration_evidence_audit_v134()
        correlations = report["geometry_vs_telemetry_correlations"]
        self.assertAlmostEqual(correlations["braking_distance_share"]["pearson_r"], 0.111)
        self.assertAlmostEqual(correlations["braking_active_time_share"]["pearson_r"], -0.028)
        self.assertAlmostEqual(correlations["full_throttle_distance_share"]["pearson_r"], -0.385)

    def test_four_category_global_fit_is_rejected_and_not_production(self):
        report = build_calibration_evidence_audit_v134()
        fit = report["four_category_global_fit_diagnostic"]
        self.assertEqual(fit["status"], "rejected_diagnostic_only_not_production")
        self.assertAlmostEqual(fit["rmse_s"], 5.602)
        self.assertGreater(fit["maximum_absolute_error_s"], 10.0)
        self.assertFalse(report["production_policy"]["production_coefficients_published"])

    def test_v132_provisional_speeds_and_overlays_remain_unchanged(self):
        policy = build_calibration_evidence_audit_v134()["production_policy"]
        self.assertFalse(policy["calibration_ready"])
        self.assertTrue(policy["v132_provisional_category_speeds_must_remain_unchanged"])
        self.assertFalse(policy["radius_to_speed_law_approved"])
        self.assertTrue(policy["braking_and_traction_are_overlays_not_extra_physical_segments"])
        self.assertFalse(policy["simulation_started"])


if __name__ == "__main__":
    unittest.main()
