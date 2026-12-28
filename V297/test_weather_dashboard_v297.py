import unittest

from V111.f1_web_service_v111 import validate_dashboard


def valid_dashboard():
    rows = [{"position": i, "driver": f"Driver {i}", "team": f"Team {(i-1)//3+1}", "elapsed_s": 100.0 + i} for i in range(1, 19)]
    return {
        "schema_version": 1, "completed_grands_prix": 1,
        "grand_prix_order": ["Abu Dhabi"],
        "rounds": [{"grand_prix": "Abu Dhabi", "classification": rows, "safety_car_laps": [], "safety_car_transitions": []}],
        "driver_championship": [{"driver": f"Driver {i}", "team": f"Team {(i-1)//3+1}"} for i in range(1, 19)],
        "team_championship": [{"team": f"Team {i}"} for i in range(1, 7)],
        "points_totals": {"drivers": 26, "teams": 26},
    }


def weather_report():
    return {
        "version": "V292", "seed": 2027, "rain_scenario": "RAIN",
        "rain_by_lap": {"2": 0.6}, "deterministic": True,
        "timeline": [
            {"lap": 1, "condition": "DRY", "rainfall": "NONE", "air_temp_c": 24.0,
             "track_temp_c": 35.0, "humidity_pct": 55.0, "wind_kph": 10.0, "track_wetness": 0.0},
            {"lap": 2, "condition": "WET", "rainfall": "RAIN", "air_temp_c": 23.0,
             "track_temp_c": 28.0, "humidity_pct": 80.0, "wind_kph": 10.0, "track_wetness": 72.0},
        ],
    }


class V297WeatherDashboardValidationTests(unittest.TestCase):
    def test_existing_v104_dashboard_without_weather_remains_valid(self):
        payload = valid_dashboard()
        self.assertIs(validate_dashboard(payload), payload)

    def test_v296_weather_metadata_is_accepted_when_complete_and_deterministic(self):
        payload = valid_dashboard()
        payload["weather_by_gp"] = {"Abu Dhabi": weather_report()}
        payload["weather_integration"] = {
            "version": "V296", "weather_generator": "V292",
            "deterministic": True, "historical_observations_used_as_weather": False,
        }
        self.assertIs(validate_dashboard(payload), payload)

    def test_weather_metadata_must_cover_exactly_the_dashboard_calendar(self):
        payload = valid_dashboard()
        payload["weather_by_gp"] = {"Monza": weather_report()}
        payload["weather_integration"] = {"version": "V296", "weather_generator": "V292", "deterministic": True}
        with self.assertRaisesRegex(ValueError, "exactly the dashboard Grand Prix"):
            validate_dashboard(payload)

    def test_non_finite_weather_values_are_rejected(self):
        payload = valid_dashboard()
        report = weather_report()
        report["timeline"][1]["track_wetness"] = float("nan")
        payload["weather_by_gp"] = {"Abu Dhabi": report}
        payload["weather_integration"] = {"version": "V296", "weather_generator": "V292", "deterministic": True}
        with self.assertRaisesRegex(ValueError, "invalid weather field track_wetness"):
            validate_dashboard(payload)

    def test_weather_provenance_must_match_v292(self):
        payload = valid_dashboard()
        report = weather_report()
        report["version"] = "V291"
        payload["weather_by_gp"] = {"Abu Dhabi": report}
        payload["weather_integration"] = {"version": "V296", "weather_generator": "V292", "deterministic": True}
        with self.assertRaisesRegex(ValueError, "invalid V292 weather report"):
            validate_dashboard(payload)



    def test_dashboard_ui_exposes_weather_tab_and_timeline_fields(self):
        from pathlib import Path
        from V111 import f1_web_service_v111 as service
        html = (Path(service.WEB_ROOT) / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="weatherTab"', html)
        self.assertIn('id="tab-weather"', html)
        self.assertIn('p.weather_by_gp', html)
        self.assertIn('report.timeline', html)
        self.assertIn('safe(row.track_temp_c)', html)
        self.assertIn('safe(row.track_wetness)', html)
        self.assertIn('["drivers","teams","rounds","events","weather","team"]', html)

    def test_invalid_rain_intensity_is_rejected(self):
        payload = valid_dashboard()
        report = weather_report()
        report["rain_by_lap"]["2"] = 1.1
        payload["weather_by_gp"] = {"Abu Dhabi": report}
        payload["weather_integration"] = {"version": "V296", "weather_generator": "V292", "deterministic": True}
        with self.assertRaisesRegex(ValueError, "invalid rain intensity schedule"):
            validate_dashboard(payload)

if __name__ == "__main__":
    unittest.main()
