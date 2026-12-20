import unittest

from V135.f1_cota_portion_alignment_pilot_v135 import build_cota_portion_alignment_pilot_v135


class V135CotaPortionAlignmentPilotTests(unittest.TestCase):
    def test_alignment_is_a_high_resolution_forward_fit_with_circular_start_offset(self):
        report = build_cota_portion_alignment_pilot_v135()
        alignment = report["alignment"]
        self.assertEqual(report["pilot_version"], "V135")
        self.assertEqual(alignment["track_point_count"], 1102)
        self.assertEqual(alignment["lap_start_track_point_index"], 6)
        self.assertEqual(alignment["v132_portion_sequence_start_point_index"], 1080)
        self.assertEqual(alignment["portion_sequence_start_to_lap_start_points"], 28)
        self.assertTrue(alignment["portion_sequence_wraps_across_start_finish"])
        self.assertEqual(alignment["point_to_portion_coverage"], 1102)
        self.assertLess(alignment["alignment_rmse_m"], 7.0)

    def test_six_dry_qualifying_laps_are_used(self):
        report = build_cota_portion_alignment_pilot_v135()
        self.assertEqual(len(report["sample_laps"]), 6)
        self.assertEqual(report["source"]["weather_rainfall"], 0)
        self.assertAlmostEqual(report["sample_laps"][0]["lap_s"], 92.330)
        self.assertAlmostEqual(report["sample_laps"][-1]["lap_s"], 92.974)

    def test_measured_category_speeds_are_not_promoted_to_production(self):
        report = build_cota_portion_alignment_pilot_v135()
        measured = report["category_speed_medians_kmh"]
        provisional = report["v132_provisional_category_speeds_kmh"]
        self.assertLess(measured["straight"], provisional["straight"])
        self.assertLess(measured["fast"], provisional["fast"])
        status = report["status"]
        self.assertEqual(status["calibration_status"], "single_circuit_pilot_only_not_production")
        self.assertFalse(status["production_coefficients_changed"])
        self.assertFalse(status["v132_speeds_replaced"])
        self.assertFalse(status["simulation_started"])
        self.assertFalse(status["generalisation_validated"])

    def test_normalised_category_times_reconcile_to_perfect_car_anchor(self):
        report = build_cota_portion_alignment_pilot_v135()
        for key in ("measured_telemetry", "v132_provisional"):
            self.assertAlmostEqual(sum(report["normalised_category_times_s"][key].values()), 91.330, places=3)


if __name__ == "__main__":
    unittest.main()
