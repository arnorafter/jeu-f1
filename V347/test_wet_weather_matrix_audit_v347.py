import unittest
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V346.wet_weather_scenario_matrix_v346 import build_wet_weather_scenario_matrix_v346
from V347.wet_weather_matrix_audit_v347 import WetWeatherMatrixAuditErrorV347, audit_wet_weather_matrix_v347

class WetWeatherMatrixAuditV347Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matrix = build_wet_weather_scenario_matrix_v346(
            seed=3472026, race_laps_by_gp={gp: 12 for gp in OFFICIAL_GPS})

    def test_audit_covers_all_72_cases(self):
        result = audit_wet_weather_matrix_v347(self.matrix)
        self.assertEqual((result["gp_count"], result["profile_count"], result["case_count"]), (18, 4, 72))
        self.assertEqual(len(result["cases"]), 72)
        self.assertTrue(all(v["case_count"] == 18 for v in result["profile_summaries"].values()))

    def test_case_metrics_are_bounded_and_complete(self):
        result = audit_wet_weather_matrix_v347(self.matrix)
        for case in result["cases"]:
            self.assertEqual(case["lap_count"], 12)
            self.assertGreaterEqual(case["peak_research_water"], 0)
            self.assertLessEqual(case["peak_research_water"], 1)
            self.assertGreaterEqual(case["cross_model_alignment_pct"], 0)
            self.assertLessEqual(case["cross_model_alignment_pct"], 100)

    def test_drying_profile_has_no_rain_laps(self):
        result = audit_wet_weather_matrix_v347(self.matrix)
        drying = [row for row in result["cases"] if row["profile"] == "drying_track"]
        self.assertEqual(len(drying), 18)
        self.assertTrue(all(row["rain_lap_count"] == 0 for row in drying))

    def test_rejects_incomplete_or_wrong_version_matrix(self):
        with self.assertRaises(WetWeatherMatrixAuditErrorV347):
            audit_wet_weather_matrix_v347({"version": "V345"})
        broken = dict(self.matrix)
        broken["reports_by_gp"] = dict(self.matrix["reports_by_gp"])
        broken["reports_by_gp"].pop(OFFICIAL_GPS[0])
        with self.assertRaises(WetWeatherMatrixAuditErrorV347):
            audit_wet_weather_matrix_v347(broken)

    def test_diagnostic_does_not_promote_rules(self):
        result = audit_wet_weather_matrix_v347(self.matrix)
        self.assertTrue(result["research_only"])
        self.assertFalse(result["research_coefficients_promoted_to_game_rules"])
        self.assertFalse(result["approved_v255_windows_modified"])
        self.assertFalse(result["production_race_engine_modified"])
        self.assertFalse(result["final_compound_choice_available"])

if __name__ == "__main__":
    unittest.main()
