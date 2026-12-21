import json
import unittest

from V147.f1_australia_centerline_interpolated_overlay_v147 import build_australia_centerline_interpolated_overlay_v147


class V147AustraliaCenterlineInterpolationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_australia_centerline_interpolated_overlay_v147()
        print("V147_REPORT=" + json.dumps({
            "alignment_rmse_m": cls.report["alignment_rmse_m"],
            "mean_brake_active_s_per_lap": cls.report["mean_brake_active_s_per_lap"],
            "mean_full_throttle_s_per_lap": cls.report["mean_full_throttle_s_per_lap"],
            "mean_traction_proxy_s_per_lap": cls.report["mean_traction_proxy_s_per_lap"],
            "laps": [{
                "driver_number": row["driver_number"],
                "lap_number": row["lap_number"],
                "centerline_progress_clamped_step_count": row["centerline_progress_clamped_step_count"],
                "centerline_interpolated_car_interval_count": row["centerline_interpolated_car_interval_count"],
                "brake_active_s": row["brake_active_s"],
                "full_throttle_s": row["full_throttle_s"],
                "traction_proxy_s": row["traction_proxy_s"],
            } for row in cls.report["laps"]],
            "mean_category_exposures_per_lap": cls.report["mean_category_exposures_per_lap"],
        }, ensure_ascii=False, sort_keys=True))

    def test_six_laps_and_all_valid_car_intervals_are_mapped(self):
        report = self.report
        self.assertEqual(report["pilot_version"], "V147")
        self.assertEqual(report["selected_lap_count"], 6)
        self.assertTrue(report["conclusion"]["all_car_intervals_mapped_once"])
        self.assertTrue(all(row["location_sample_count"] >= 290 for row in report["laps"]))
        self.assertTrue(all(row["centerline_interpolated_car_interval_count"] > 250 for row in report["laps"]))

    def test_interpolated_exposures_remain_bounded_and_stable(self):
        for row in self.report["laps"]:
            self.assertTrue(row["exposures_within_telemetry_coverage"])
            self.assertGreater(row["brake_event_count"], 0)
            self.assertLessEqual(row["traction_proxy_s"], row["full_throttle_s"] + 1e-8)
            self.assertLessEqual(row["brake_active_s"], row["telemetry_coverage_s"] + 1e-8)
        self.assertAlmostEqual(self.report["mean_brake_active_s_per_lap"], 8.920833333333334, places=5)
        self.assertAlmostEqual(self.report["mean_full_throttle_s_per_lap"], 53.89675, places=5)
        self.assertAlmostEqual(self.report["mean_traction_proxy_s_per_lap"], 3.87025, places=5)

    def test_no_production_parameters_or_chronos_change(self):
        conclusion = self.report["conclusion"]
        self.assertTrue(conclusion["braking_and_traction_are_overlays_not_extra_track_portions"])
        self.assertFalse(conclusion["exposure_times_added_to_lap_chrono"])
        self.assertFalse(conclusion["production_coefficients_changed"])
        self.assertFalse(conclusion["v132_provisional_speeds_replaced"])
        self.assertFalse(conclusion["game_rules_changed"])
        self.assertFalse(conclusion["simulation_started"])


if __name__ == "__main__":
    unittest.main()
