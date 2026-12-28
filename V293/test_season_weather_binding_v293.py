import json
import tempfile
import unittest
from pathlib import Path

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V117.fixtures_v117 import synthetic_complete_input
from V293.season_weather_binding_v293 import (
    SeasonWeatherBindingError,
    build_season_plans_v293,
    launch_season_v293,
)


class SeasonWeatherBindingV293Tests(unittest.TestCase):
    def test_builds_all_18_plans_and_generates_missing_weather(self):
        payload = synthetic_complete_input()
        for row in payload["rounds"]:
            row.pop("air_temp_c")
            row.pop("track_temp_c")
        result = build_season_plans_v293(payload)
        self.assertEqual(len(result["plans"]), 18)
        self.assertEqual(result["weather_report"]["generated_grand_prix_count"], 18)
        self.assertEqual(tuple(p.gp for p in result["plans"]), OFFICIAL_GPS)
        for plan in result["plans"]:
            self.assertIsNotNone(plan.config.weather.air_temp_c)
            self.assertIsNotNone(plan.config.weather.track_temp_c)
            self.assertEqual(plan.config.weather.rain_intensity, 0)
        self.assertEqual(
            result["weather_report"]["weather_by_gp"]["Hockenheim"]["source"],
            "V292_procedural_game_weather",
        )
        self.assertNotEqual(
            result["weather_report"]["weather_by_gp"]["Hockenheim"]["timeline"]["climate_profile"],
            result["weather_report"]["weather_by_gp"]["Nürburgring"]["timeline"]["climate_profile"],
        )

    def test_explicit_weather_is_preserved_exactly(self):
        payload = synthetic_complete_input()
        expected = [
            (row["air_temp_c"], row["track_temp_c"]) for row in payload["rounds"]
        ]
        result = build_season_plans_v293(payload)
        actual = [
            (plan.config.weather.air_temp_c, plan.config.weather.track_temp_c)
            for plan in result["plans"]
        ]
        self.assertEqual(actual, expected)
        self.assertEqual(result["weather_report"]["generated_grand_prix_count"], 0)
        self.assertEqual(result["weather_report"]["explicit_grand_prix_count"], 18)

    def test_partial_explicit_weather_fills_only_missing_field(self):
        payload = synthetic_complete_input()
        payload["rounds"][0].pop("track_temp_c")
        explicit_air = payload["rounds"][0]["air_temp_c"]
        result = build_season_plans_v293(payload)
        self.assertEqual(result["plans"][0].config.weather.air_temp_c, explicit_air)
        self.assertIsNotNone(result["plans"][0].config.weather.track_temp_c)
        report = result["weather_report"]["weather_by_gp"]["Abu Dhabi"]
        self.assertEqual(report["filled_fields"], ["track_temp_c"])

    def test_null_weather_fields_are_treated_as_missing(self):
        payload = synthetic_complete_input()
        payload["rounds"][0]["air_temp_c"] = None
        payload["rounds"][0]["track_temp_c"] = None
        result = build_season_plans_v293(payload)
        self.assertIsNotNone(result["plans"][0].config.weather.air_temp_c)
        self.assertIsNotNone(result["plans"][0].config.weather.track_temp_c)
        self.assertEqual(
            result["weather_report"]["weather_by_gp"]["Abu Dhabi"]["filled_fields"],
            ["air_temp_c", "track_temp_c"],
        )

    def test_v273_seed_generation_is_reproducible_and_explicit_seed_wins(self):
        payload = synthetic_complete_input()
        payload["season_name"] = "Saison 2027 V293"
        for row in payload["rounds"]:
            row.pop("seed")
        payload["rounds"][0]["seed"] = 777
        first = build_season_plans_v293(payload)
        second = build_season_plans_v293(payload)
        self.assertEqual(
            [p.config.seed for p in first["plans"]],
            [p.config.seed for p in second["plans"]],
        )
        self.assertEqual(first["plans"][0].config.seed, 777)
        self.assertEqual(
            first["weather_report"]["weather_by_gp"]["Silverstone"]["timeline"],
            second["weather_report"]["weather_by_gp"]["Silverstone"]["timeline"],
        )

    def test_does_not_mutate_caller_payload(self):
        payload = synthetic_complete_input()
        original = {
            "rounds": [dict(row) for row in payload["rounds"]],
            "drivers": [dict(row) for row in payload["drivers"]],
        }
        build_season_plans_v293(payload)
        self.assertEqual(payload["rounds"], original["rounds"])
        self.assertEqual(payload["drivers"], original["drivers"])

    def test_launches_full_season_through_v119_and_persists_weather_report(self):
        payload = synthetic_complete_input()
        for row in payload["rounds"]:
            row.pop("air_temp_c")
            row.pop("track_temp_c")
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season-v293.json"
            result = launch_season_v293(payload, target)
            saved = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(result["status"], "completed")
        self.assertTrue(result["simulation_started"])
        self.assertEqual(result["completed_grands_prix"], 18)
        self.assertEqual(len(saved["rounds"]), 18)
        self.assertEqual(saved["procedural_weather"]["generated_grand_prix_count"], 18)
        self.assertEqual(result["procedural_weather"]["grand_prix_count"], 18)

    def test_missing_seed_without_season_name_is_rejected(self):
        payload = synthetic_complete_input()
        for row in payload["rounds"]:
            row.pop("seed")
        with self.assertRaisesRegex(SeasonWeatherBindingError, "season_name"):
            build_season_plans_v293(payload)

    def test_rejects_misaligned_calendar(self):
        payload = synthetic_complete_input()
        payload["rounds"][0]["gp"] = "Nürburgring"
        with self.assertRaisesRegex(SeasonWeatherBindingError, "calendar order"):
            build_season_plans_v293(payload)


if __name__ == "__main__":
    unittest.main()
