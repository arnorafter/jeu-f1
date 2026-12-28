import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from V111.f1_web_service_v111 import validate_dashboard
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V117.fixtures_v117 import synthetic_complete_input
from V297.rain_enabled_v119_launcher_v297 import launch_rain_enabled_season_v297


class RainEnabledV119LaunchV297Tests(unittest.TestCase):
    def test_launches_v119_prepared_full_season_with_rain_and_publishes_dashboard(self):
        payload = synthetic_complete_input()
        for row in payload["rounds"]:
            row.pop("air_temp_c")
            row.pop("track_temp_c")
        for driver in payload["drivers"]:
            driver.pop("initial_fuel_kg")
        original = json.loads(json.dumps(payload))
        intensities = {gp: 0.55 for gp in OFFICIAL_GPS}
        observations = []

        def adjust(plan, completed):
            observations.append((plan.gp, len(completed)))
            return plan

        with tempfile.TemporaryDirectory() as folder, patch(
            "V297.rain_enabled_v119_launcher_v297.build_new_game_readiness_v118",
            return_value={"ready_for_simulation": True, "missing_categories": [], "partial_categories": []},
        ):
            target = Path(folder) / "season-v297.json"
            result = launch_rain_enabled_season_v297(
                payload,
                target,
                rain_intensity_by_gp=intensities,
                rain_override=True,
                plan_adjuster=adjust,
            )
            saved = json.loads(target.read_text(encoding="utf-8"))

        self.assertEqual(payload, original)
        self.assertEqual(result["status"], "completed")
        self.assertTrue(result["simulation_started"])
        self.assertEqual(result["completed_grands_prix"], 18)
        self.assertEqual(result["driver_count"], 18)
        self.assertEqual(result["grand_prix_order"], list(OFFICIAL_GPS))
        self.assertEqual(saved["completed_grands_prix"], 18)
        self.assertEqual(len(saved["rounds"]), 18)
        self.assertEqual(len(saved["driver_championship"]), 18)
        self.assertEqual(len(saved["team_championship"]), 6)
        self.assertEqual(saved["season_launch_integration"]["version"], "V297")
        self.assertTrue(saved["season_launch_integration"]["between_round_plan_adjuster"])
        self.assertEqual(len(observations), 18)
        self.assertEqual(observations[0], (OFFICIAL_GPS[0], 0))
        self.assertEqual(observations[-1], (OFFICIAL_GPS[-1], 17))
        self.assertEqual(result["fuel_calculated_driver_count"], 18)
        self.assertEqual(result["temperature_preparation"]["generated_grand_prix_count"], 18)
        self.assertTrue(all(saved["weather_by_gp"][gp]["rain_by_lap"] for gp in OFFICIAL_GPS))
        self.assertIs(validate_dashboard(saved), saved)

    def test_refuses_to_replace_an_existing_season_before_preparation(self):
        payload = synthetic_complete_input()
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            target.write_text('{"saved":"previous"}', encoding="utf-8")
            with patch("V297.rain_enabled_v119_launcher_v297.build_new_game_readiness_v118", side_effect=AssertionError("readiness must not run when target exists")):
                with self.assertRaisesRegex(FileExistsError, "already exists"):
                    launch_rain_enabled_season_v297(
                    payload, target,
                    rain_intensity_by_gp={gp: 0.5 for gp in OFFICIAL_GPS},
                        rain_override=True,
                    )
            self.assertEqual(json.loads(target.read_text(encoding="utf-8")), {"saved": "previous"})

    def test_requires_explicit_intensity_and_does_not_publish_partial_season(self):
        payload = synthetic_complete_input()
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            with patch(
                "V297.rain_enabled_v119_launcher_v297.build_new_game_readiness_v118",
                return_value={"ready_for_simulation": True, "missing_categories": [], "partial_categories": []},
            ):
                with self.assertRaisesRegex(ValueError, "explicit rain intensity"):
                    launch_rain_enabled_season_v297(
                        payload, target, rain_intensity_by_gp={}, rain_override=True
                    )
            self.assertFalse(target.exists())

    def test_fails_closed_when_v118_readiness_is_not_satisfied(self):
        payload = synthetic_complete_input()
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            with patch(
                "V297.rain_enabled_v119_launcher_v297.build_new_game_readiness_v118",
                return_value={
                    "ready_for_simulation": False,
                    "missing_categories": ["base_pace", "incident_policy"],
                    "partial_categories": ["weather_safety_car"],
                },
            ):
                with self.assertRaisesRegex(RuntimeError, "V118 readiness gate"):
                    launch_rain_enabled_season_v297(
                        payload, target,
                        rain_intensity_by_gp={gp: 0.5 for gp in OFFICIAL_GPS},
                        rain_override=True,
                    )
            self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
