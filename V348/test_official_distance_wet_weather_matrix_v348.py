import unittest
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V347.wet_weather_matrix_audit_v347 import audit_wet_weather_matrix_v347
from V348.official_distance_wet_weather_matrix_v348 import (
    OfficialDistanceWeatherMatrixErrorV348,
    build_official_distance_wet_weather_matrix_v348,
)

class OfficialDistanceWetWeatherMatrixV348Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = build_official_distance_wet_weather_matrix_v348(seed=3482026)

    def test_uses_exact_v272_lap_counts_for_all_gps(self):
        expected = {gp: get_official_race_distance_v272(gp)["race_laps"] for gp in OFFICIAL_GPS}
        self.assertEqual(self.result["race_laps_by_gp"], expected)
        self.assertEqual(tuple(self.result["official_gp_order"]), OFFICIAL_GPS)
        self.assertTrue(self.result["full_official_reference_distances_used"])

    def test_builds_72_cases_at_real_reference_distances(self):
        self.assertEqual((self.result["gp_count"], self.result["profile_count"],
                          self.result["case_count"]), (18, 4, 72))
        for gp in OFFICIAL_GPS:
            laps = self.result["race_laps_by_gp"][gp]
            for report in self.result["scenario_matrix"]["reports_by_gp"][gp].values():
                self.assertEqual(report["race_laps"], laps)
                self.assertEqual(len(report["laps"]), laps)

    def test_v347_audit_accepts_full_distance_matrix(self):
        audit = audit_wet_weather_matrix_v347(self.result["scenario_matrix"])
        self.assertEqual(audit["case_count"], 72)
        self.assertEqual(sum(row["lap_count"] for row in audit["cases"]),
                         4 * sum(self.result["race_laps_by_gp"].values()))

    def test_deterministic_for_same_seed(self):
        second = build_official_distance_wet_weather_matrix_v348(seed=3482026)
        self.assertEqual(self.result, second)

    def test_rejects_incomplete_drainage_and_preserves_research_only_status(self):
        with self.assertRaises(OfficialDistanceWeatherMatrixErrorV348):
            build_official_distance_wet_weather_matrix_v348(seed=1, circuit_drainage_by_gp={})
        self.assertTrue(self.result["research_only"])
        self.assertFalse(self.result["production_race_engine_modified"])
        self.assertFalse(self.result["approved_v255_windows_modified"])
        self.assertFalse(self.result["research_coefficients_promoted_to_game_rules"])

if __name__ == "__main__":
    unittest.main()
