import json
import unittest

from V145.f1_australia_brake_throttle_overlay_v145 import build_australia_brake_throttle_overlay_v145


class V145AustraliaBrakeThrottleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_australia_brake_throttle_overlay_v145()
        print("V145_REPORT=" + json.dumps({
            "alignment_rmse_m": cls.report["alignment_rmse_m"],
            "mean_brake_active_s_per_lap": cls.report["mean_brake_active_s_per_lap"],
            "mean_full_throttle_s_per_lap": cls.report["mean_full_throttle_s_per_lap"],
            "mean_traction_proxy_s_per_lap": cls.report["mean_traction_proxy_s_per_lap"],
            "laps": [{
                "driver_number": row["driver_number"],
                "lap_number": row["lap_number"],
                "car_data_sample_count": row["car_data_sample_count"],
                "telemetry_coverage_pct": row["telemetry_coverage_pct"],
                "excluded_internal_gap_s": row["excluded_internal_gap_s"],
                "excluded_internal_gap_count": row["excluded_internal_gap_count"],
                "excluded_gps_gap_interval_count": row["excluded_gps_gap_interval_count"],
                "coverage_status": row["coverage_status"],
                "brake_active_s": row["brake_active_s"],
                "full_throttle_s": row["full_throttle_s"],
                "traction_proxy_s": row["traction_proxy_s"],
                "brake_event_count": row["brake_event_count"],
            } for row in cls.report["laps"]],
            "mean_category_exposures_per_lap": cls.report["mean_category_exposures_per_lap"],
            "precise_mean_category_exposures_per_lap": cls.report["precise_mean_category_exposures_per_lap"],
            "portion_comparison_count": cls.report["six_pilot_portion_comparison"]["distinct_physical_portions_compared"],
        }, ensure_ascii=False, sort_keys=True))

    def test_exact_six_v144_laps_use_original_car_data_samples(self):
        report = self.report
        self.assertEqual(report["pilot_version"], "V145")
        self.assertEqual(report["selected_lap_count"], 6)
        self.assertEqual(
            {(row["driver_number"], row["lap_number"]) for row in report["laps"]},
            {(1, 20), (55, 17), (11, 21), (16, 14), (4, 18), (81, 17)},
        )
        self.assertTrue(all(280 <= row["car_data_sample_count"] <= 300 for row in report["laps"]))

    def test_telemetry_coverage_and_exposures_are_bounded(self):
        for row in self.report["laps"]:
            self.assertGreater(row["telemetry_coverage_pct"], 80.0)
            self.assertLess(row["telemetry_coverage_pct"], 94.0)
            self.assertEqual(row["coverage_status"], "insufficient_for_calibration")
            self.assertGreater(row["excluded_gps_gap_interval_count"], 0)
            self.assertLessEqual(row["telemetry_coverage_pct"], 100.0)
            self.assertGreaterEqual(row["excluded_internal_gap_count"], 0)
            self.assertLessEqual(row["telemetry_coverage_s"] + row["excluded_internal_gap_s"], row["telemetry_span_s"] + 1e-8)
            self.assertTrue(row["exposures_within_telemetry_coverage"])
            precise = row["precise_portion_exposures"]
            self.assertTrue(precise["time_conserved"])
            self.assertGreaterEqual(precise["excluded_interval_count"], 1)
            self.assertAlmostEqual(precise["allocated_elapsed_s"], row["telemetry_coverage_s"], places=7)
            self.assertAlmostEqual(sum(x["duration_s"] for x in precise["portions"]), row["telemetry_coverage_s"], places=7)
            self.assertAlmostEqual(sum(row["portion_times_s"].values()), row["official_lap_s"], places=5)
            self.assertLessEqual(row["traction_proxy_s"], row["full_throttle_s"] + 1e-8)
            self.assertLessEqual(row["brake_active_s"], row["telemetry_coverage_s"] + 1e-8)
            self.assertGreater(row["brake_event_count"], 0)

    def test_brake_and_traction_remain_overlays(self):
        conclusion = self.report["conclusion"]
        self.assertTrue(conclusion["braking_and_traction_are_overlays_not_extra_track_portions"])
        self.assertFalse(conclusion["exposure_times_added_to_lap_chrono"])
        self.assertFalse(conclusion["production_coefficients_changed"])
        self.assertFalse(conclusion["v132_provisional_speeds_replaced"])
        self.assertFalse(conclusion["game_rules_changed"])
        self.assertFalse(conclusion["simulation_started"])
        self.assertGreater(len(self.report["mean_category_exposures_per_lap"]), 0)
        self.assertGreater(len(self.report["precise_mean_category_exposures_per_lap"]), 0)
        comparison = self.report["six_pilot_portion_comparison"]
        self.assertEqual(comparison["driver_count"], 6)
        self.assertGreater(comparison["distinct_physical_portions_compared"], 0)
        self.assertTrue(all(len(row["drivers"]) == 6 for row in comparison["portions"]))
        self.assertTrue(all(row["precise_portion_exposures"]["time_conserved"] for row in self.report["laps"]))


if __name__ == "__main__":
    unittest.main()
