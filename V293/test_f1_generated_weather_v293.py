import unittest
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V293.f1_generated_weather_v293 import bind_generated_weather_v293, generate_weather_for_gp_v293

class GeneratedWeatherV293Tests(unittest.TestCase):
    def test_generates_reproducible_complete_weather_for_all_18_gps(self):
        for gp in OFFICIAL_GPS:
            first = generate_weather_for_gp_v293(gp, "Saison test 2027")
            second = generate_weather_for_gp_v293(gp, "Saison test 2027")
            self.assertEqual(first, second)
            self.assertIsInstance(first["air_temp_c"], float)
            self.assertIsInstance(first["track_temp_c"], float)
            self.assertGreaterEqual(first["track_temp_c"], first["air_temp_c"] + 3)
            self.assertFalse(first["weather_source"]["is_observed_weather"])

    def test_different_seasons_can_generate_different_conditions(self):
        gp = OFFICIAL_GPS[0]
        self.assertNotEqual(generate_weather_for_gp_v293(gp, "2027"), generate_weather_for_gp_v293(gp, "2028"))

    def test_binder_preserves_explicit_weather_and_fills_missing_rounds(self):
        payload = {"season_name":"2027","rounds":[
            {"gp":OFFICIAL_GPS[0],"air_temp_c":25.0,"track_temp_c":35.0},
            *[{"gp":gp} for gp in OFFICIAL_GPS[1:]]
        ]}
        result = bind_generated_weather_v293(payload)
        self.assertEqual(result["rounds"][0]["air_temp_c"],25.0)
        self.assertEqual(result["rounds"][0]["track_temp_c"],35.0)
        self.assertEqual(len(result["rounds"]),18)
        self.assertTrue(all("air_temp_c" in row and "track_temp_c" in row for row in result["rounds"]))

    def test_rejects_partial_weather_and_unknown_gp(self):
        with self.assertRaisesRegex(ValueError,"both"):
            bind_generated_weather_v293({"season_name":"2027","rounds":[{"gp":OFFICIAL_GPS[0],"air_temp_c":20}]})
        with self.assertRaisesRegex(ValueError,"unknown official"):
            generate_weather_for_gp_v293("Monaco","2027")

if __name__ == "__main__":
    unittest.main()
