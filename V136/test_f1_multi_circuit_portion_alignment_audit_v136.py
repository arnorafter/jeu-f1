import unittest

from V136.f1_multi_circuit_portion_alignment_audit_v136 import build_multi_circuit_portion_alignment_audit_v136


class V136MultiCircuitPortionAlignmentTests(unittest.TestCase):
    def test_two_circuits_pass_and_abu_dhabi_is_rejected(self):
        report = build_multi_circuit_portion_alignment_audit_v136()
        self.assertEqual(report["audit_version"], "V136")
        rows = {row["gp"]: row for row in report["circuits"]}
        self.assertEqual(rows["États-Unis"]["status"], "accepted_for_pilot")
        self.assertEqual(rows["Monza"]["status"], "accepted_for_pilot")
        self.assertEqual(rows["Abu Dhabi"]["status"], "rejected_geometry_mismatch")
        self.assertLess(rows["États-Unis"]["alignment_rmse_m"], 10)
        self.assertLess(rows["Monza"]["alignment_rmse_m"], 10)
        self.assertGreater(rows["Abu Dhabi"]["alignment_rmse_m"], 10)
        self.assertGreater(rows["Abu Dhabi"]["geometry_length_difference_vs_geojson_pct"], 5)

    def test_portion_point_mapping_is_complete_and_circular_offsets_are_explicit(self):
        report = build_multi_circuit_portion_alignment_audit_v136()
        for row in report["circuits"]:
            self.assertEqual(row["portion_point_coverage"], {"unassigned": 0, "overlap": 0})
            self.assertGreater(row["circular_offset_points"], 0)
            self.assertNotEqual(row["portion_sequence_start_index"], row["lap_start_index"])

    def test_category_speed_profiles_vary_by_circuit(self):
        report = build_multi_circuit_portion_alignment_audit_v136()
        differences = report["monza_speed_difference_pct_vs_cota"]
        self.assertAlmostEqual(differences["straight"], 20.10, places=2)
        self.assertAlmostEqual(differences["fast"], 16.99, places=2)
        self.assertFalse(report["conclusion"]["one_global_speed_per_category_is_sufficient"])
        self.assertTrue(report["conclusion"]["per_circuit_telemetry_profiles_required"])

    def test_no_production_physics_or_simulation_is_changed(self):
        conclusion = build_multi_circuit_portion_alignment_audit_v136()["conclusion"]
        self.assertFalse(conclusion["production_calibration_ready"])
        self.assertFalse(conclusion["production_coefficients_changed"])
        self.assertFalse(conclusion["v132_speeds_replaced"])
        self.assertFalse(conclusion["simulation_started"])


if __name__ == "__main__":
    unittest.main()
