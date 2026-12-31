import unittest
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V292.procedural_race_weather_v292 import CLIMATE_PROFILES, ProceduralWeatherError, climate_profile_v292, generate_race_weather_v292

class ProceduralWeatherV292Tests(unittest.TestCase):
    def test_exact_18_profiles_and_distinct_german_circuits(self):
        self.assertEqual(set(OFFICIAL_GPS),set(CLIMATE_PROFILES))
        self.assertEqual(len(OFFICIAL_GPS),18)
        self.assertNotEqual(climate_profile_v292("Hockenheim"),climate_profile_v292("Nürburgring"))
    def test_german_rain_session_probabilities_match_v352_climatology(self):
        self.assertEqual(climate_profile_v292("Hockenheim")["rain_session_chance_pct"], 32)
        self.assertEqual(climate_profile_v292("Nürburgring")["rain_session_chance_pct"], 27)

    def test_fixed_seed_reproduces_timeline(self):
        a=generate_race_weather_v292("Silverstone",52,20261228)
        self.assertEqual(a,generate_race_weather_v292("Silverstone",52,20261228))
        self.assertEqual(len(a["timeline"]),52)
        self.assertFalse(a["historical_observation"])
    def test_different_seeds_change_timeline(self):
        self.assertNotEqual(generate_race_weather_v292("Silverstone",52,1)["timeline"],generate_race_weather_v292("Silverstone",52,2)["timeline"])
    def test_forced_dry_race(self):
        a=generate_race_weather_v292("Bahreïn",57,"dry",rain_override=False)
        self.assertEqual(a["rain_scenario"],"DRY")
        self.assertTrue(all(x["track_wetness"]==0 and x["condition"]=="DRY" for x in a["timeline"]))
    def test_forced_rain_evolves_and_recedes(self):
        a=generate_race_weather_v292("Nürburgring",60,42,rain_override=True)
        self.assertEqual(a["rain_scenario"],"RAIN")
        self.assertTrue(any(x["track_wetness"]>20 for x in a["timeline"]))
        self.assertTrue(all(0<=x["track_wetness"]<=100 for x in a["timeline"]))
        self.assertEqual([x["lap"] for x in a["timeline"]],list(range(1,61)))
    def test_all_18_outputs_stay_in_ranges(self):
        for gp in OFFICIAL_GPS:
            for row in generate_race_weather_v292(gp,70,f"test-{gp}")["timeline"]:
                self.assertTrue(-20<=row["air_temp_c"]<=60)
                self.assertTrue(-20<=row["track_temp_c"]<=80)
                self.assertTrue(15<=row["humidity_pct"]<=100)
                self.assertGreaterEqual(row["wind_kph"],0)
    def test_invalid_inputs_rejected(self):
        for args in [("Monaco",50,1),("Monza",0,1),("Monza",201,1),("Monza",50,True)]:
            with self.assertRaises(ProceduralWeatherError): generate_race_weather_v292(*args)

if __name__=="__main__": unittest.main(verbosity=2)
