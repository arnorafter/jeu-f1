from __future__ import annotations

import copy
import unittest

from V242.session_specific_setup_optima_v242 import (
    OptimaResolutionError,
    SHARED_PARAMETERS,
    SESSION_SPECIFIC_PARAMETERS,
    _resolve_hidden_optima_v242,
    calculate_setup_penalty_v242,
)

GPS = [
    "Abu Dhabi", "Mexico", "Canada", "Brazil", "Australia", "Silverstone",
    "Monza", "Imola", "Espagne", "Autriche", "Hockenheim", "Nürburgring",
    "Zandvoort", "Japon", "Belgique", "Bahreïn", "États-Unis", "Chine",
]
WEATHERS = ("DRY", "WET", "SOAKED")


def fixture_records(gp: str, weather: str):
    records = []
    base = 35
    for i, parameter in enumerate(SHARED_PARAMETERS):
        records.append({
            "gp": gp, "season": 2027, "weather": weather,
            "session": "ALL_SESSIONS", "parameter": parameter,
            "optimal_value": base + i, "status": "APPROVED",
        })
    # Explicit synthetic fixture values solely to test session routing.
    for i, parameter in enumerate(SESSION_SPECIFIC_PARAMETERS):
        records.extend([
            {"gp": gp, "season": 2027, "weather": weather,
             "session": "QUALIFYING", "parameter": parameter,
             "optimal_value": 70 + i, "status": "APPROVED"},
            {"gp": gp, "season": 2027, "weather": weather,
             "session": "RACE", "parameter": parameter,
             "optimal_value": 60 + i, "status": "APPROVED"},
        ])
    return records


class V242Tests(unittest.TestCase):
    def test_all_18_gps_and_three_weather_states_route_correctly(self):
        for gp in GPS:
            for weather in WEATHERS:
                records = fixture_records(gp, weather)
                qualifying = _resolve_hidden_optima_v242(
                    records, gp=gp, season=2027, weather=weather, session="QUALIFYING"
                )
                race = _resolve_hidden_optima_v242(
                    records, gp=gp, season=2027, weather=weather, session="RACE"
                )
                self.assertEqual(set(qualifying), set(SHARED_PARAMETERS) | set(SESSION_SPECIFIC_PARAMETERS))
                for parameter in SHARED_PARAMETERS:
                    self.assertEqual(qualifying[parameter], race[parameter])
                for parameter in SESSION_SPECIFIC_PARAMETERS:
                    self.assertNotEqual(qualifying[parameter], race[parameter])

    def test_no_all_sessions_fallback_for_engine_targets(self):
        records = fixture_records("Monza", "DRY")
        records = [r for r in records if r["parameter"] != "engine_race_mode" or r["session"] == "ALL_SESSIONS"]
        records.append({"gp":"Monza","season":2027,"weather":"DRY","session":"ALL_SESSIONS",
                        "parameter":"engine_race_mode","optimal_value":65,"status":"APPROVED"})
        with self.assertRaises(OptimaResolutionError):
            _resolve_hidden_optima_v242(records, gp="Monza", season=2027,
                                        weather="DRY", session="RACE")

    def test_unapproved_duplicate_and_invalid_values_are_rejected(self):
        records = fixture_records("Monza", "DRY")
        bad = copy.deepcopy(records)
        bad[0]["status"] = "PROVISIONAL"
        with self.assertRaises(OptimaResolutionError):
            _resolve_hidden_optima_v242(bad, gp="Monza", season=2027, weather="DRY", session="RACE")
        bad = copy.deepcopy(records) + [copy.deepcopy(records[0])]
        with self.assertRaises(OptimaResolutionError):
            _resolve_hidden_optima_v242(bad, gp="Monza", season=2027, weather="DRY", session="RACE")
        bad = copy.deepcopy(records)
        bad[0]["optimal_value"] = True
        with self.assertRaises(OptimaResolutionError):
            _resolve_hidden_optima_v242(bad, gp="Monza", season=2027, weather="DRY", session="RACE")

    def test_penalty_integration_does_not_disclose_targets(self):
        records = fixture_records("Monza", "DRY")
        selected = {name: 50 for name in (
            "front_wing", "rear_wing", "ride_height", "engine_race_mode",
            "engine_qualifying_mode", "suspension", "brake_balance", "differential"
        )}
        result = calculate_setup_penalty_v242(
            selected, records, gp="Monza", season=2027, weather="DRY", session="RACE"
        )
        self.assertEqual(result["version"], "V242")
        self.assertFalse(result["hidden_optima_exposed"])
        self.assertFalse(result["parameter_breakdown_exposed"])
        self.assertNotIn("hidden_optima", result)
        self.assertNotIn("total_deviation_points_internal", result)

    def test_no_silent_cross_weather_or_cross_season_match(self):
        records = fixture_records("Monza", "DRY")
        with self.assertRaises(OptimaResolutionError):
            _resolve_hidden_optima_v242(records, gp="Monza", season=2028, weather="DRY", session="RACE")
        with self.assertRaises(OptimaResolutionError):
            _resolve_hidden_optima_v242(records, gp="Monza", season=2027, weather="WET", session="RACE")


if __name__ == "__main__":
    unittest.main()
