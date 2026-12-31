import unittest
import sys
from types import SimpleNamespace
from unittest.mock import patch, Mock
import pandas as pd
from V290.race_weather_reference_v290 import (
    _EVENT_NAMES, _OPENF1_LOCATIONS, build_race_weather_reference_v290,
    load_race_weather_v290, load_openf1_weather_v290, validate_weather_samples_v290,
)

class RaceWeatherV290Tests(unittest.TestCase):
    def test_exact_18_gp_mapping_includes_both_german_references(self):
        self.assertEqual(len(_EVENT_NAMES), 18)
        self.assertEqual(_EVENT_NAMES["Hockenheim"], "German Grand Prix")
        self.assertEqual(_EVENT_NAMES["Nürburgring"], "Eifel Grand Prix")

    def test_canada_openf1_location_uses_official_accented_city_name(self):
        self.assertEqual(_OPENF1_LOCATIONS["Canada"], ("Canada", "Montréal"))

    def test_median_of_paired_actual_race_samples(self):
        result = validate_weather_samples_v290([
            {"AirTemp": 20, "TrackTemp": 27}, {"AirTemp": 22, "TrackTemp": 29},
            {"AirTemp": 24, "TrackTemp": 31}, {"AirTemp": None, "TrackTemp": 35},
            {"AirTemp": float("nan"), "TrackTemp": 35},
        ], "Hockenheim", 2019)
        self.assertEqual((result["air_temp_c"], result["track_temp_c"]), (22.0, 29.0))
        self.assertEqual(result["sample_count"], 3)
        self.assertEqual(result["session"], "R")

    def test_rejects_empty_data_and_unknown_gp(self):
        with self.assertRaisesRegex(ValueError, "no valid paired"):
            validate_weather_samples_v290([], "Nürburgring", 2020)
        with self.assertRaisesRegex(ValueError, "unknown GP"):
            validate_weather_samples_v290([], "Monaco", 2020)

    def test_loads_nurburgring_2020_eifel_race_session(self):
        fake = type("Session", (), {"load": lambda self, **kwargs: None, "weather_data": pd.DataFrame([
            {"AirTemp": 8.0, "TrackTemp": 17.0}, {"AirTemp": 10.0, "TrackTemp": 19.0}
        ])})()
        fastf1 = SimpleNamespace(get_session=Mock(return_value=fake))
        with patch.dict(sys.modules, {"fastf1": fastf1}):
            result = load_race_weather_v290("Nürburgring")
        fastf1.get_session.assert_called_once_with(2020, "Eifel Grand Prix", "R")
        self.assertEqual((result["air_temp_c"], result["track_temp_c"]), (9.0, 18.0))

    def test_openf1_public_weather_provider_uses_race_session_and_paired_fields(self):
        sessions = Mock()
        sessions.json.return_value = [{"session_key": 12345}]
        sessions.raise_for_status.return_value = None
        weather = Mock()
        weather.json.return_value = [
            {"air_temperature": 21.0, "track_temperature": 30.0},
            {"air_temperature": 23.0, "track_temperature": 34.0},
            {"air_temperature": 22.0, "track_temperature": 32.0},
        ]
        weather.raise_for_status.return_value = None
        requests = SimpleNamespace(get=Mock(side_effect=[sessions, weather]))
        with patch.dict(sys.modules, {"requests": requests}):
            result = load_openf1_weather_v290("Monza")
        self.assertEqual((result["air_temp_c"], result["track_temp_c"]), (22.0, 32.0))
        self.assertEqual(result["sample_count"], 3)
        self.assertEqual(result["source"], "OpenF1 public historical race weather API")
        self.assertEqual(requests.get.call_count, 2)
        self.assertEqual(requests.get.call_args_list[0].kwargs["params"]["session_name"], "Race")
        self.assertEqual(requests.get.call_args_list[1].kwargs["params"]["session_key"], 12345)

    def test_openf1_rejects_pre_2023_german_races_without_fallback_values(self):
        with self.assertRaisesRegex(ValueError, "coverage starts in 2023"):
            load_openf1_weather_v290("Hockenheim")
        with self.assertRaisesRegex(ValueError, "coverage starts in 2023"):
            load_openf1_weather_v290("Nürburgring")

    def test_builder_requires_exact_18_gp_coverage(self):
        with patch("V290.race_weather_reference_v290.load_race_weather_v290",
                   side_effect=lambda gp: {"gp": gp}):
            self.assertEqual(len(build_race_weather_reference_v290()), 18)

if __name__ == "__main__":
    unittest.main(verbosity=2)
