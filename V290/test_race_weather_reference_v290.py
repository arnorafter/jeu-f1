import unittest
from unittest.mock import patch, Mock
from V290.race_weather_reference_v290 import (
    _EVENT_NAMES, build_race_weather_reference_v290,
    load_race_weather_v290, load_openf1_weather_v290, validate_weather_samples_v290,\n
)

from V290.verified_race_weather_dataset_v290 import load_verified_race_weather_reference_v290\n\nclass RaceWeatherV290Tests(unittest.TestCase):
    def test_exact_18_gp_mapping_includes_both_german_references(self):
        self.assertEqual(len(_EVENT_NAMES), 18)
        self.assertEqual(_EVENT_NAMES["Hockenheim"], "German Grand Prix")
        self.assertEqual(_EVENT_NAMES["Nürburgring"], "Eifel Grand Prix")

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

    def test_uses_official_race_weather_reports_for_both_german_gps(self):
        hockenheim = load_race_weather_v290("Hockenheim")
        eifel = load_race_weather_v290("Nürburgring")
        self.assertEqual((hockenheim["air_temp_c"], hockenheim["track_temp_c"]), (22.0, 28.0))
        self.assertIn("Pirelli", hockenheim["source"])
        self.assertIn("2019-german-grand-prix", hockenheim["source_url"])
        self.assertEqual((eifel["air_temp_c"], eifel["track_temp_c"]), (8.0, 17.0))
        self.assertIn("Haas", eifel["source"])
        self.assertIn("race-recap-eifel-grand-prix", eifel["source_url"])

    def test_openf1_public_weather_provider_uses_race_session_and_paired_fields(self):
        import V290.race_weather_reference_v290 as source
        source._OPENF1_SESSION_CACHE.clear()
        sessions = Mock()
        sessions.json.return_value = [{"session_key": 12345, "country_name": "Italy", "location": "Monza"}]
        sessions.raise_for_status.return_value = None
        weather = Mock()
        weather.json.return_value = [
            {"air_temperature": 21.0, "track_temperature": 30.0},
            {"air_temperature": 23.0, "track_temperature": 34.0},
            {"air_temperature": 22.0, "track_temperature": 32.0},
        ]
        weather.raise_for_status.return_value = None
        with patch("requests.get", side_effect=[sessions, weather]) as get:
            result = load_openf1_weather_v290("Monza")
        self.assertEqual((result["air_temp_c"], result["track_temp_c"]), (22.0, 32.0))
        self.assertEqual(result["sample_count"], 3)
        self.assertEqual(result["source"], "OpenF1 public historical race weather API")
        self.assertEqual(get.call_count, 2)
        self.assertEqual(get.call_args_list[0].kwargs["params"]["session_name"], "Race")
        self.assertEqual(get.call_args_list[1].kwargs["params"]["session_key"], 12345)

    def test_openf1_matches_accented_canadian_location_from_year_index(self):
        import V290.race_weather_reference_v290 as source
        source._OPENF1_SESSION_CACHE.clear()
        sessions = Mock()
        sessions.json.return_value = [{"session_key": 456, "country_name": "Canada", "location": "Montréal"}]
        sessions.raise_for_status.return_value = None
        weather = Mock()
        weather.json.return_value = [{"air_temperature": 18, "track_temperature": 25}]
        weather.raise_for_status.return_value = None
        with patch("requests.get", side_effect=[sessions, weather]) as get:
            result = load_openf1_weather_v290("Canada")
        self.assertEqual(result["sample_count"], 1)
        self.assertEqual(result["air_temp_c"], 18.0)
        self.assertEqual(get.call_args_list[0].kwargs["params"], {"year": 2026, "session_name": "Race"})

    def test_openf1_rejects_pre_2023_german_races_without_fallback_values(self):
        with self.assertRaisesRegex(ValueError, "coverage starts in 2023"):
            load_openf1_weather_v290("Hockenheim")
        with self.assertRaisesRegex(ValueError, "coverage starts in 2023"):
            load_openf1_weather_v290("Nürburgring")

    def test_verified_weather_dataset_covers_all_18_gp_with_provenance(self):
        records = load_verified_race_weather_reference_v290()
        self.assertEqual(len(records), 18)
        self.assertEqual(records["Hockenheim"]["air_temp_c"], 22.0)
        self.assertEqual(records["Hockenheim"]["track_temp_c"], 28.0)
        self.assertEqual(records["Nürburgring"]["air_temp_c"], 8.0)
        self.assertEqual(records["Nürburgring"]["track_temp_c"], 17.0)
        self.assertTrue(all(row["session"] == "R" for row in records.values()))
        self.assertTrue(all(row["source_url"].startswith("https://") for row in records.values()))

    def test_builder_requires_exact_18_gp_coverage(self):
        with patch("V290.race_weather_reference_v290.load_race_weather_v290",
                   side_effect=lambda gp: {"gp": gp}):
            self.assertEqual(len(build_race_weather_reference_v290()), 18)

if __name__ == "__main__":
    unittest.main(verbosity=2)
