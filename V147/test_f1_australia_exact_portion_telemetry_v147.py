# Regression suite for exact Australia GPS/car_data allocation.
import json
import unittest

from V147.f1_australia_exact_portion_telemetry_v147 import build_australia_exact_portion_telemetry_v147


class V147AustraliaExactPortionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_australia_exact_portion_telemetry_v147()
        print("V147_REPORT=" + json.dumps({
            "alignment": cls.report["alignment"],
            "physical_portion_count": cls.report["physical_portion_count"],
            "comparison_portion_count": cls.report["six_pilot_portion_comparison"]["distinct_physical_portions_compared"],
            "precise_mean_category_exposures_per_lap": cls.report["precise_mean_category_exposures_per_lap"],
            "top_time_gap_portions": [{
                "portion_index": portion["portion_index"],
                "fastest_portion_time_s": portion["fastest_portion_time_s"],
                "max_gap_to_fastest_s": max(driver["gap_to_fastest_s"] for driver in portion["drivers"]),
                "drivers": [{
                    "driver_number": driver["driver_number"],
                    "gap_to_fastest_s": driver["gap_to_fastest_s"],
                    "dominant_signature": driver["dominant_signature"],
                } for driver in sorted(portion["drivers"], key=lambda row: row["gap_to_fastest_s"], reverse=True)],
            } for portion in sorted(
                cls.report["six_pilot_portion_comparison"]["portions"],
                key=lambda row: max(driver["gap_to_fastest_s"] for driver in row["drivers"]),
                reverse=True,
            )[:12]],
            "laps": [{
                "driver_number": row["driver_number"],
                "lap_number": row["lap_number"],
                "location_sample_count": row["location_sample_count"],
                "car_data_sample_count": row["car_data_sample_count"],
                "telemetry_coverage_pct": row["telemetry_coverage_pct"],
                "excluded_internal_gap_s": row["excluded_internal_gap_s"],
                "gps_mean_projection_error_m": row["gps_mean_projection_error_m"],
                "allocated_elapsed_s": row["exposure"]["allocated_elapsed_s"],
                "portion_count": len(row["exposure"]["portions"]),
            } for row in cls.report["laps"]],
        }, ensure_ascii=False, sort_keys=True))

    def test_exact_six_original_reference_laps(self):
        report = self.report
        self.assertEqual(report["pilot_version"], "V147")
        self.assertEqual(report["selected_lap_count"], 6)
        self.assertEqual(
            {(row["driver_number"], row["lap_number"]) for row in report["laps"]},
            {(1, 20), (55, 17), (11, 21), (16, 14), (4, 18), (81, 17)},
        )
        self.assertTrue(all(280 <= row["location_sample_count"] <= 310 for row in report["laps"]))
        self.assertTrue(all(280 <= row["car_data_sample_count"] <= 300 for row in report["laps"]))

    def test_all_intervals_are_allocated_once_and_gaps_are_excluded(self):
        for lap in self.report["laps"]:
            exposure = lap["exposure"]
            self.assertTrue(exposure["time_conserved"])
            self.assertGreaterEqual(exposure["excluded_interval_count"], 1)
            self.assertGreaterEqual(lap["telemetry_coverage_pct"], 94.0)
            self.assertLessEqual(lap["telemetry_coverage_pct"], 100.0)
            self.assertAlmostEqual(
                sum(row["duration_s"] for row in exposure["portions"]),
                exposure["elapsed_s"], places=7,
            )
            indices = [row["portion_index"] for row in exposure["portions"]]
            self.assertEqual(len(indices), len(set(indices)))
            self.assertAlmostEqual(sum(lap["portion_times_s"].values()), lap["official_lap_s"], places=5)

    def test_real_car_data_driver_identity_survives_portion_mapping(self):
        for lap in self.report["laps"]:
            self.assertEqual(lap["exposure"]["driver_number"], lap["driver_number"])

    def test_six_pilots_compared_on_same_existing_physical_portions(self):
        report = self.report
        comparison = report["six_pilot_portion_comparison"]
        self.assertEqual(comparison["driver_count"], 6)
        self.assertGreater(comparison["distinct_physical_portions_compared"], 0)
        self.assertGreaterEqual(report["physical_portion_count"], 70)
        self.assertTrue(all(len(row["drivers"]) == 6 for row in comparison["portions"]))
        self.assertGreater(len(report["precise_mean_category_exposures_per_lap"]), 0)

    def test_production_physics_and_chronos_are_untouched(self):
        conclusion = self.report["conclusion"]
        self.assertTrue(conclusion["all_original_location_samples_used"])
        self.assertTrue(conclusion["all_six_laps_have_time_conserved_exposures"])
        self.assertTrue(conclusion["no_physical_portion_double_counted"])
        self.assertTrue(conclusion["all_six_pilots_compared_on_common_portions"])
        self.assertFalse(conclusion["exposure_times_added_to_lap_chrono"])
        self.assertFalse(conclusion["production_coefficients_changed"])
        self.assertFalse(conclusion["game_rules_changed"])
        self.assertFalse(conclusion["simulation_started"])


if __name__ == "__main__":
    unittest.main()
