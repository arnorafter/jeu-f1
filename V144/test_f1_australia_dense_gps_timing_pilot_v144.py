import json
import unittest

from V144.f1_australia_dense_gps_timing_pilot_v144 import build_australia_dense_gps_timing_pilot_v144


class V144AustraliaDenseGpsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_australia_dense_gps_timing_pilot_v144()
        print("V144_REPORT=" + json.dumps({
            "alignment": cls.report["alignment"],
            "mean_category_time_s": cls.report["mean_category_time_s"],
            "laps": [{
                "driver_number": row["driver_number"],
                "official_lap_s": row["official_lap_s"],
                "gps_sample_count": row["gps_sample_count"],
                "mean_gps_projection_error_m": row["mean_gps_projection_error_m"],
                "max_gps_projection_error_m": row["max_gps_projection_error_m"],
                "portion_count_with_time": row["portion_count_with_time"],
                "time_scale_to_official_lap": row["time_scale_to_official_lap"],
            } for row in cls.report["laps"]],
        }, ensure_ascii=False, sort_keys=True))

    def test_six_real_dry_laps_use_150_original_gps_samples_each(self):
        report = self.report
        self.assertEqual(report["pilot_version"], "V144")
        self.assertEqual(report["circuit"], "Australie")
        self.assertEqual(report["selected_lap_count"], 6)
        self.assertEqual({row["gps_sample_count"] for row in report["laps"]}, {150})
        self.assertTrue(all(row["car_data_sample_count"] >= 280 for row in report["laps"]))

    def test_alignment_and_portion_timing_are_valid(self):
        report = self.report
        self.assertGreater(report["track_point_count"], 800)
        self.assertGreater(report["portion_count"], 10)
        self.assertLess(report["alignment"]["rmse_m"], 20.0)
        for lap in report["laps"]:
            self.assertTrue(lap["distance_allocation_conserves_elapsed_time"])
            self.assertTrue(lap["time_conserved_to_official_lap"])
            self.assertAlmostEqual(lap["allocated_elapsed_after_scale_s"], lap["official_lap_s"], places=6)
            self.assertGreater(lap["portion_count_with_time"], 0)

    def test_category_times_reconcile_and_production_is_unchanged(self):
        self.assertAlmostEqual(
            self.report["mean_category_time_total_s"],
            sum(self.report["mean_category_time_s"].values()),
            places=6,
        )
        conclusion = self.report["conclusion"]
        self.assertTrue(conclusion["all_laps_reconcile_to_official_duration"])
        self.assertFalse(conclusion["production_coefficients_changed"])
        self.assertFalse(conclusion["v132_provisional_speeds_replaced"])
        self.assertFalse(conclusion["game_rules_changed"])
        self.assertFalse(conclusion["simulation_started"])


if __name__ == "__main__":
    unittest.main()
