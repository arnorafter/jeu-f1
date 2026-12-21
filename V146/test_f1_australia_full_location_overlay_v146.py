import json
import unittest

from V146.f1_australia_full_location_overlay_v146 import build_australia_full_location_overlay_v146
from V147.f1_australia_centerline_interpolated_overlay_v147 import build_australia_centerline_interpolated_overlay_v147


class V146AustraliaFullLocationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_australia_full_location_overlay_v146()
        print("V146_REPORT=" + json.dumps({
            "alignment": cls.report["alignment"],
            "mean_brake_active_s_per_lap": cls.report["mean_brake_active_s_per_lap"],
            "mean_full_throttle_s_per_lap": cls.report["mean_full_throttle_s_per_lap"],
            "mean_traction_proxy_s_per_lap": cls.report["mean_traction_proxy_s_per_lap"],
            "laps": [{
                "driver_number": row["driver_number"],
                "lap_number": row["lap_number"],
                "location_sample_count": row["location_sample_count"],
                "car_data_sample_count": row["car_data_sample_count"],
                "telemetry_coverage_pct": row["telemetry_coverage_pct"],
                "gps_mean_projection_error_m": row["gps_mean_projection_error_m"],
                "gps_max_projection_error_m": row["gps_max_projection_error_m"],
                "brake_active_s": row["brake_active_s"],
                "full_throttle_s": row["full_throttle_s"],
                "traction_proxy_s": row["traction_proxy_s"],
                "brake_event_count": row["brake_event_count"],
            } for row in cls.report["laps"]],
            "mean_category_exposures_per_lap": cls.report["mean_category_exposures_per_lap"],
        }, ensure_ascii=False, sort_keys=True))

    def test_all_original_location_records_are_used_for_the_six_reference_laps(self):
        report = self.report
        self.assertEqual(report["pilot_version"], "V146")
        self.assertEqual(report["selected_lap_count"], 6)
        self.assertEqual(
            {(row["driver_number"], row["lap_number"]) for row in report["laps"]},
            {(1, 20), (55, 17), (11, 21), (16, 14), (4, 18), (81, 17)},
        )
        self.assertEqual(
            {row["location_sample_count"] for row in report["laps"]},
            {290, 302, 303, 304, 307},
        )
        self.assertTrue(all(280 <= row["car_data_sample_count"] <= 300 for row in report["laps"]))

    def test_dense_alignment_and_exposures_are_valid(self):
        report = self.report
        self.assertEqual(report["alignment"]["sample_count"], 300)
        self.assertLess(report["alignment"]["rmse_m"], 20.0)
        for row in report["laps"]:
            self.assertGreater(row["telemetry_coverage_pct"], 96.0)
            self.assertLessEqual(row["telemetry_coverage_pct"], 100.0)
            self.assertLess(row["gps_mean_projection_error_m"], 10.0)
            self.assertTrue(row["exposures_within_telemetry_coverage"])
            self.assertGreater(row["brake_event_count"], 0)
            self.assertLessEqual(row["traction_proxy_s"], row["full_throttle_s"] + 1e-8)

    def test_production_and_physical_chrono_are_untouched(self):
        conclusion = self.report["conclusion"]
        self.assertTrue(conclusion["braking_and_traction_are_overlays_not_extra_track_portions"])
        self.assertFalse(conclusion["exposure_times_added_to_lap_chrono"])
        self.assertFalse(conclusion["production_coefficients_changed"])
        self.assertFalse(conclusion["v132_provisional_speeds_replaced"])
        self.assertFalse(conclusion["game_rules_changed"])
        self.assertFalse(conclusion["simulation_started"])


if __name__ == "__main__":
    unittest.main()


class V147CenterlineInterpolationRegression(unittest.TestCase):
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

    def test_v147_interpolates_all_six_laps(self):
        self.assertEqual(self.report["pilot_version"], "V147")
        self.assertEqual(self.report["selected_lap_count"], 6)
        self.assertTrue(self.report["conclusion"]["all_car_intervals_mapped_once"])
        self.assertTrue(all(row["location_sample_count"] >= 290 for row in self.report["laps"]))
        self.assertTrue(all(row["centerline_interpolated_car_interval_count"] > 250 for row in self.report["laps"]))

    def test_v147_exposures_remain_bounded_and_stable(self):
        for row in self.report["laps"]:
            self.assertTrue(row["exposures_within_telemetry_coverage"])
            self.assertGreater(row["brake_event_count"], 0)
            self.assertLessEqual(row["traction_proxy_s"], row["full_throttle_s"] + 1e-8)
            self.assertLessEqual(row["brake_active_s"], row["telemetry_coverage_s"] + 1e-8)
        self.assertAlmostEqual(self.report["mean_brake_active_s_per_lap"], 8.920833333333334, places=5)
        self.assertAlmostEqual(self.report["mean_full_throttle_s_per_lap"], 53.89675, places=5)
        self.assertAlmostEqual(self.report["mean_traction_proxy_s_per_lap"], 3.87025, places=5)

    def test_v147_keeps_all_production_inputs_untouched(self):
        conclusion = self.report["conclusion"]
        self.assertTrue(conclusion["braking_and_traction_are_overlays_not_extra_track_portions"])
        self.assertFalse(conclusion["exposure_times_added_to_lap_chrono"])
        self.assertFalse(conclusion["production_coefficients_changed"])
        self.assertFalse(conclusion["v132_provisional_speeds_replaced"])
        self.assertFalse(conclusion["game_rules_changed"])
        self.assertFalse(conclusion["simulation_started"])
