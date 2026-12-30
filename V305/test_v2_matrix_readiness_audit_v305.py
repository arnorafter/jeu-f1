import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V305.v2_matrix_readiness_audit_v305 import audit_v2_matrix_readiness_v305


class V2MatrixReadinessV305Tests(unittest.TestCase):
    def test_real_v174_coverage_is_partial_and_missing_gps_are_not_imputed(self):
        report = audit_v2_matrix_readiness_v305()
        self.assertEqual(report["game_driver_count"], 18)
        self.assertEqual(report["game_circuit_count"], 18)
        self.assertEqual(report["circuits_with_v174_exposure"], 11)
        self.assertEqual(report["circuits_missing_exposure"], 7)
        self.assertEqual(len(report["missing_game_gps"]), 7)
        self.assertEqual(set(report["missing_game_gps"]) | {r["game_gp"] for r in report["exposure_rows"]}, set(OFFICIAL_GPS))
        self.assertFalse(report["missing_circuits_imputed"])
        self.assertFalse(report["seconds_calculated"])

    def test_ap_detector_is_flagged_as_incomplete(self):
        report = audit_v2_matrix_readiness_v305()
        self.assertLess(report["ap_detector_capture_ratio"], 0.25)
        self.assertGreater(report["ap_slow_corner_exit_opportunities_sum_11_circuits"],
                           report["ap_detector_events_sum_11_circuits"])

    def test_weather_and_instrumentation_role_are_preserved(self):
        report = audit_v2_matrix_readiness_v305()
        self.assertIn("instrumentation only", report["v174_telemetry_driver_role"])
        statuses = {row["weather_status"] for row in report["exposure_rows"]}
        self.assertIn("weather_unverified", statuses)
        self.assertIn("mixed_weather_not_filterable", statuses)

    def test_v2_selected_coefficients_remain_unchanged(self):
        report = audit_v2_matrix_readiness_v305()
        self.assertEqual(report["coefficient_baseline"], "V2")
        self.assertAlmostEqual(report["coefficient_sum"], 0.009)
        self.assertEqual(report["calculation_status"],
                         "BLOCKED_INCOMPLETE_18_CIRCUIT_EXPOSURE_AND_AP_EVENT_DEFINITION")
        self.assertFalse(report["production_coefficients_changed"])


if __name__ == "__main__":
    unittest.main()
