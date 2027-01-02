import unittest

from V298.live_race_weather_v298 import (
    LiveWeatherErrorV298, observe_live_weather_v298, prepare_live_weather_v298,
)


class LiveRaceWeatherV298Tests(unittest.TestCase):
    def test_weather_is_deterministic_for_same_gp_distance_and_seed(self):
        first = prepare_live_weather_v298("Abu Dhabi", 58, 20261219)
        second = prepare_live_weather_v298("Abu Dhabi", 58, 20261219)
        self.assertEqual(first, second)
        self.assertEqual(first["version"], "V292")
        self.assertEqual(first["data_origin"], "procedurally_generated_game_weather")
        self.assertFalse(first["historical_observation"])
        self.assertEqual(len(first["timeline"]), 58)

    def test_live_observation_contains_only_the_requested_lap(self):
        report = prepare_live_weather_v298("Silverstone", 52, 20261219)
        observed = observe_live_weather_v298(report, 7)
        self.assertEqual(observed["lap"], 7)
        self.assertEqual(observed["condition"], report["timeline"][6]["condition"])
        self.assertEqual(observed["rainfall"], report["timeline"][6]["rainfall"])
        self.assertFalse(observed["physics_applied"])
        self.assertFalse(observed["wet_tyre_physics_enabled"])
        self.assertFalse(observed["historical_observation"])
        self.assertNotIn("timeline", observed)
        self.assertNotIn("rain_window", observed)

    def test_extended_race_holds_final_weather_observation(self):
        report = prepare_live_weather_v298("Monza", 10, 1234)
        observed = observe_live_weather_v298(report, 13)
        self.assertEqual(observed["lap"], 13)
        self.assertEqual(observed["weather_source_lap"], 10)
        self.assertTrue(observed["extended_race_weather"])
        for key in ("condition", "air_temp_c", "track_temp_c", "humidity_pct",
                    "wind_kph", "track_wetness", "rainfall"):
            self.assertEqual(observed[key], report["timeline"][-1][key])

    def test_rejects_non_positive_or_non_integer_lap(self):
        report = prepare_live_weather_v298("Monza", 10, 1234)
        for lap in (0, True, 1.5):
            with self.subTest(lap=lap):
                with self.assertRaises(LiveWeatherErrorV298):
                    observe_live_weather_v298(report, lap)

    def test_rejects_non_v292_or_historical_report(self):
        report = prepare_live_weather_v298("Monza", 10, 1234)
        for altered in (
            {**report, "version": "V291"},
            {**report, "historical_observation": True},
            {**report, "deterministic": False},
        ):
            with self.subTest(report=altered.get("version")):
                with self.assertRaises(LiveWeatherErrorV298):
                    observe_live_weather_v298(altered, 1)

    def test_rejects_incomplete_or_non_contiguous_timeline(self):
        report = prepare_live_weather_v298("Monza", 3, 1234)
        broken = {**report, "timeline": [dict(report["timeline"][0]), dict(report["timeline"][1]), {}]}
        with self.assertRaises(LiveWeatherErrorV298):
            observe_live_weather_v298(broken, 3)
        broken = {**report, "timeline": [dict(report["timeline"][0]), {**report["timeline"][1], "lap": 3}]}
        with self.assertRaises(LiveWeatherErrorV298):
            observe_live_weather_v298(broken, 2)


if __name__ == "__main__":
    unittest.main()
