import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V345.wet_weather_scenario_matrix_v345 import (
    SCENARIO_PROFILES,
    WetScenarioMatrixErrorV345,
    build_scenario_inputs_v345,
    build_wet_weather_scenario_matrix_v345,
)


class WetScenarioMatrixV345Tests(unittest.TestCase):
    def test_four_profiles_have_distinct_intended_inputs(self):
        shower = build_scenario_inputs_v345("brief_shower", 20)
        persistent = build_scenario_inputs_v345("persistent_rain", 20)
        heavy = build_scenario_inputs_v345("heavy_rain", 20)
        drying = build_scenario_inputs_v345("drying_track", 20)
        self.assertGreater(sum(v > 0 for v in persistent["rain_intensity_by_lap"].values()),
                           sum(v > 0 for v in shower["rain_intensity_by_lap"].values()))
        self.assertGreater(max(heavy["rain_intensity_by_lap"].values()),
                           max(persistent["rain_intensity_by_lap"].values()))
        self.assertEqual(sum(drying["rain_intensity_by_lap"].values()), 0)
        self.assertEqual(drying["initial_water"], 0.65)
        self.assertGreater(shower["wind_drying_by_lap"][1], persistent["wind_drying_by_lap"][1])

    def test_rejects_unknown_profile_and_too_short_race(self):
        with self.assertRaises(WetScenarioMatrixErrorV345):
            build_scenario_inputs_v345("monsoon", 20)
        with self.assertRaises(WetScenarioMatrixErrorV345):
            build_scenario_inputs_v345("brief_shower", 3)

    def test_matrix_covers_18_gps_and_four_profiles(self):
        result = build_wet_weather_scenario_matrix_v345(
            seed=3452026,
            race_laps_by_gp={gp: 12 for gp in OFFICIAL_GPS},
        )
        self.assertEqual(result["gp_count"], 18)
        self.assertEqual(result["scenario_count"], 4)
        self.assertEqual(result["case_count"], 72)
        self.assertEqual(set(result["reports_by_gp"]), set(OFFICIAL_GPS))
        self.assertTrue(all(set(cases) == set(SCENARIO_PROFILES)
                            for cases in result["reports_by_gp"].values()))
        self.assertFalse(result["production_race_engine_modified"])
        self.assertFalse(result["approved_v255_windows_modified"])

    def test_matrix_is_deterministic(self):
        args = dict(seed=3452026, race_laps_by_gp={gp: 8 for gp in OFFICIAL_GPS})
        first = build_wet_weather_scenario_matrix_v345(**args)
        second = build_wet_weather_scenario_matrix_v345(**args)
        self.assertEqual(first, second)

    def test_rejects_incomplete_gp_or_drainage_maps(self):
        laps = {gp: 8 for gp in OFFICIAL_GPS}
        with self.assertRaisesRegex(WetScenarioMatrixErrorV345, "18 official"):
            build_wet_weather_scenario_matrix_v345(
                seed=1, race_laps_by_gp={gp: 8 for gp in OFFICIAL_GPS[:-1]}
            )
        with self.assertRaisesRegex(WetScenarioMatrixErrorV345, "18 official"):
            build_wet_weather_scenario_matrix_v345(
                seed=1, race_laps_by_gp=laps, circuit_drainage_by_gp={}
            )


if __name__ == "__main__":
    unittest.main()
