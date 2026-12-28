import unittest
from unittest.mock import patch

from V290.openf1_race_weather_source_v290 import (
    bind_openf1_weather_v290,
    fetch_openf1_weather_v290,
)


class OpenF1WeatherSourceV290Tests(unittest.TestCase):
    def test_aggregates_median_from_explicit_session(self):
        seen = []
        rows = [
            {"date": "2024-01-01T10:00:00Z", "air_temperature": 20, "track_temperature": 30},
            {"date": "2024-01-01T10:01:00Z", "air_temperature": 24, "track_temperature": 40},
            {"date": "2024-01-01T10:02:00Z", "air_temperature": 22, "track_temperature": 35},
            {"date": "2024-01-01T10:03:00Z", "air_temperature": None, "track_temperature": float("nan")},
        ]

        def fetch(url):
            seen.append(url)
            if "/sessions?" in url:
                return [{"session_key": 9662, "session_name": "Race", "meeting_key": 1208}]
            return rows

        result = fetch_openf1_weather_v290("9662", fetch_json=fetch)
        self.assertEqual(seen, [
            "https://api.openf1.org/v1/sessions?session_key=9662",
            "https://api.openf1.org/v1/weather?session_key=9662",
        ])
        self.assertEqual(result["air_temp_c"], 22)
        self.assertEqual(result["track_temp_c"], 35)
        self.assertEqual(result["weather_source"]["sample_count"], 3)
        self.assertEqual(result["weather_source"]["aggregation"], "median_of_finite_session_observations")

    def test_auto_resolves_race_session_from_gp_and_reference_year(self):
        seen = []
        def fetch(url):
            seen.append(url)
            if "/meetings?" in url:
                return [{"meeting_key": 1208, "circuit_short_name": "Yas Marina", "is_cancelled": False}]
            if "/sessions?" in url:
                return [{"session_key": 9662, "session_name": "Race", "meeting_key": 1208}]
            return [
                {"air_temperature": 25, "track_temperature": 35},
                {"air_temperature": 27, "track_temperature": 39},
            ]
        result = fetch_openf1_weather_v290(gp="Abu Dhabi", reference_year=2024, fetch_json=fetch)
        self.assertEqual(result["air_temp_c"], 26)
        self.assertEqual(result["track_temp_c"], 37)
        self.assertEqual(result["weather_source"]["session_key"], "9662")
        self.assertEqual(seen, [
            "https://api.openf1.org/v1/meetings?year=2024",
            "https://api.openf1.org/v1/sessions?meeting_key=1208",
            "https://api.openf1.org/v1/weather?session_key=9662",
        ])

    def test_rejects_missing_or_invalid_session_key(self):
        for key in (None, "", "latest", True, "abc"):
            with self.subTest(key=key):
                with self.assertRaises(ValueError):
                    fetch_openf1_weather_v290(key, fetch_json=lambda _: [])

    def test_rejects_empty_or_incomplete_weather(self):
        for rows in ([], [{"air_temperature": 20}], [{"track_temperature": 30}]):
            with self.subTest(rows=rows):
                def fetch(url):
                    if "/sessions?" in url:
                        return [{"session_key": 9662, "session_name": "Race"}]
                    return rows
                with self.assertRaises(ValueError):
                    fetch_openf1_weather_v290(9662, fetch_json=fetch)

    def test_rejects_non_race_sessions(self):
        def fetch(url):
            return [{"session_key": 9662, "session_name": "Qualifying"}]
        with self.assertRaisesRegex(ValueError, "completed Race session"):
            fetch_openf1_weather_v290(9662, fetch_json=fetch)

    def test_binds_only_when_round_explicitly_selects_session(self):
        calls = []
        payload = {"rounds": [
            {"gp": "Abu Dhabi", "openf1_session_key": 9662},
            {"gp": "Mexico", "air_temp_c": 20, "track_temp_c": 36},
            {"gp": "Canada"},
        ]}

        def provider(key):
            calls.append(key)
            return {
                "air_temp_c": 26.8, "track_temp_c": 31.3,
                "weather_source": {"provider": "test", "session_key": str(key)},
            }

        result = bind_openf1_weather_v290(payload, weather_provider=provider)
        self.assertEqual(calls, [9662])
        self.assertEqual(result["rounds"][0]["air_temp_c"], 26.8)
        self.assertEqual(result["rounds"][0]["track_temp_c"], 31.3)
        self.assertEqual(result["rounds"][0]["weather_source"]["provider"], "test")
        self.assertEqual(result["rounds"][1]["air_temp_c"], 20)
        self.assertNotIn("air_temp_c", result["rounds"][2])
        self.assertNotIn("air_temp_c", payload["rounds"][0])

    def test_auto_resolution_skips_unsupported_gp_and_continues(self):
        payload = {"openf1_auto_resolve": True, "rounds": [
            {"gp": "Hockenheim"},
            {"gp": "Monza"},
        ]}
        def provider(*, gp, reference_year=None):
            if gp == "Hockenheim":
                raise ValueError("reference year 2019 is outside OpenF1 coverage")
            return {"air_temp_c": 24.0, "track_temp_c": 33.0}
        with patch("V290.openf1_race_weather_source_v290.fetch_openf1_weather_v290", side_effect=provider):
            result = bind_openf1_weather_v290(payload)
        self.assertNotIn("air_temp_c", result["rounds"][0])
        self.assertEqual(result["rounds"][1]["air_temp_c"], 24.0)
        self.assertEqual(result["openf1_source_errors"][0]["gp"], "Hockenheim")

    def test_rejects_partial_explicit_weather_pair(self):
        with self.assertRaisesRegex(ValueError, "both air_temp_c and track_temp_c"):
            bind_openf1_weather_v290({"rounds": [{"gp": "Canada", "air_temp_c": 20}]})

    def test_does_not_invent_weather_without_session_key(self):
        result = bind_openf1_weather_v290({"rounds": [{"gp": "Hockenheim"}]})
        self.assertEqual(result["rounds"], [{"gp": "Hockenheim"}])


if __name__ == "__main__":
    unittest.main(verbosity=2)
