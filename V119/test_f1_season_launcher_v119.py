import json
import tempfile
import unittest
from pathlib import Path
from fixtures_v117 import synthetic_complete_input
from V119.f1_season_launcher_v119 import launch_season_v119, prepare_season_plans_v119

class V119SeasonLauncherTests(unittest.TestCase):
    def test_generates_weather_internally_for_all_18_rounds_without_external_feed(self):
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
        payload = synthetic_complete_input()
        payload["season_name"] = "Saison météo interne 2027"
        for row in payload["rounds"]:
            row.pop("air_temp_c", None)
            row.pop("track_temp_c", None)
        plans, _ = prepare_season_plans_v119(payload)
        self.assertEqual(tuple(plan.gp for plan in plans), OFFICIAL_GPS)
        for plan in plans:
            self.assertGreaterEqual(plan.config.weather.track_temp_c,
                                    plan.config.weather.air_temp_c + 3.0)
    def test_runs_and_publishes_all_18_explicitly_configured_grands_prix(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            result = launch_season_v119(synthetic_complete_input(), target)
            saved = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(result["status"], "completed")
        self.assertTrue(result["simulation_started"])
        self.assertEqual(result["completed_grands_prix"], 18)
        self.assertEqual(result["driver_count"], 18)
        self.assertEqual(saved["completed_grands_prix"], 18)
        self.assertEqual(len(saved["rounds"]), 18)
        self.assertTrue(all(len(r["classification"]) == 18 for r in saved["rounds"]))

    def test_launches_all_18_rounds_with_v273_generated_seeds(self):
        payload = synthetic_complete_input()
        payload["season_name"] = "Saison 2027 — graines V273"
        for round_input in payload["rounds"]:
            round_input.pop("seed")
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            result = launch_season_v119(payload, target)
            saved = json.loads(target.read_text(encoding="utf-8"))

        self.assertEqual(result["status"], "completed")
        self.assertTrue(result["simulation_started"])
        self.assertEqual(result["completed_grands_prix"], 18)
        self.assertEqual(saved["completed_grands_prix"], 18)
        self.assertEqual(len(saved["rounds"]), 18)
        self.assertEqual(
            [row["grand_prix"] for row in saved["rounds"]],
            result["grand_prix_order"],
        )

    def test_launches_all_18_rounds_with_five_ai_rival_teams(self):
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
        from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
        payload = synthetic_complete_input()
        payload["player_team"] = "Ferrari"
        payload["opponent_ai_enabled"] = True
        payload["opponent_ai_seed"] = 2027
        player_drivers = [
            profile.driver for profile in load_driver_profiles_v116()
            if profile.team == "Ferrari"
        ]
        parameters = (
            "front_wing", "rear_wing", "ride_height", "engine_race_mode",
            "engine_qualifying_mode", "suspension", "brake_balance", "differential",
        )
        payload["player_setups_by_gp"] = {
            gp: {
                driver: {parameter: 50 for parameter in parameters}
                for driver in player_drivers
            }
            for gp in OFFICIAL_GPS
        }
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            result = launch_season_v119(payload, target)
            saved = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(result["completed_grands_prix"], 18)
        self.assertEqual(result["opponent_ai"]["rival_team_count"], 5)
        self.assertEqual(result["opponent_ai"]["rival_driver_count"], 15)
        self.assertTrue(result["opponent_ai"]["all_18_drivers_have_approved_race_setup_penalty"])
        self.assertEqual(saved["completed_grands_prix"], 18)

    def test_player_setup_choices_activate_rival_binding_without_redundant_flag(self):
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
        from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116

        payload = synthetic_complete_input()
        payload["player_team"] = "Ferrari"
        payload.pop("opponent_ai_enabled", None)
        payload["opponent_ai_seed"] = 2027
        player_drivers = [
            profile.driver for profile in load_driver_profiles_v116()
            if profile.team == "Ferrari"
        ]
        parameters = (
            "front_wing", "rear_wing", "ride_height", "engine_race_mode",
            "engine_qualifying_mode", "suspension", "brake_balance", "differential",
        )
        payload["player_setups_by_gp"] = {
            gp: {
                driver: {parameter: 50 for parameter in parameters}
                for driver in player_drivers
            }
            for gp in OFFICIAL_GPS
        }
        with tempfile.TemporaryDirectory() as folder:
            result = launch_season_v119(payload, Path(folder) / "season.json")

        self.assertEqual(result["completed_grands_prix"], 18)
        self.assertEqual(result["opponent_ai"]["rival_team_count"], 5)
        self.assertEqual(result["opponent_ai"]["rival_driver_count"], 15)

    def test_present_but_incomplete_player_setup_payload_fails_closed(self):
        from V257.opponent_ai_season_binding_v257 import OpponentSeasonBindingError

        payload = synthetic_complete_input()
        payload["player_team"] = "Ferrari"
        payload["player_setups_by_gp"] = {}
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            with self.assertRaisesRegex(
                OpponentSeasonBindingError,
                "eight setup values for all 18 Grand Prix",
            ):
                launch_season_v119(payload, target)
            self.assertFalse(target.exists())

    def test_rejects_non_object_payload_before_touching_destination(self):
        for payload in (None, [], "season"):
            with self.subTest(payload=payload), tempfile.TemporaryDirectory() as folder:
                target = Path(folder) / "season.json"
                with self.assertRaisesRegex(ValueError, "JSON object payload"):
                    launch_season_v119(payload, target)
                self.assertFalse(target.exists())

    def test_refuses_to_overwrite_an_existing_published_season(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            target.write_text('{"historical":true}', encoding="utf-8")
            with self.assertRaisesRegex(FileExistsError, "already exists"):
                launch_season_v119(synthetic_complete_input(), target)
            self.assertEqual(json.loads(target.read_text(encoding="utf-8")), {"historical": True})

    def test_incomplete_inputs_do_not_publish_any_season(self):
        payload = synthetic_complete_input()
        payload["rounds"].pop()
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            with self.assertRaisesRegex(ValueError, "18 explicit Grand Prix"):
                launch_season_v119(payload, target)
            self.assertFalse(target.exists())


    def test_launches_all_18_rounds_with_v273_seeds_and_five_ai_rival_teams(self):
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
        from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116

        payload = synthetic_complete_input()
        for driver_input in payload["drivers"]:
            driver_input.pop("initial_fuel_kg")
        payload["season_name"] = "Saison 2027 — intégration V273/V257 avec carburant tactique"
        payload["player_team"] = "Ferrari"
        payload["opponent_ai_seed"] = 2027
        payload.pop("opponent_ai_enabled", None)
        for round_input in payload["rounds"]:
            round_input.pop("seed")
        player_drivers = [
            profile.driver for profile in load_driver_profiles_v116()
            if profile.team == "Ferrari"
        ]
        parameters = (
            "front_wing", "rear_wing", "ride_height", "engine_race_mode",
            "engine_qualifying_mode", "suspension", "brake_balance", "differential",
        )
        payload["player_setups_by_gp"] = {
            gp: {
                driver: {parameter: 50 for parameter in parameters}
                for driver in player_drivers
            }
            for gp in OFFICIAL_GPS
        }

        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            result = launch_season_v119(payload, target)
            saved = json.loads(target.read_text(encoding="utf-8"))

        self.assertEqual(result["status"], "completed")
        self.assertTrue(result["simulation_started"])
        self.assertEqual(result["completed_grands_prix"], 18)
        self.assertEqual(result["opponent_ai"]["rival_team_count"], 5)
        self.assertEqual(result["opponent_ai"]["rival_driver_count"], 15)
        self.assertEqual(result["fuel_calculated_driver_count"], 18)
        self.assertEqual(saved["completed_grands_prix"], 18)
        self.assertEqual(len(saved["rounds"]), 18)
        self.assertEqual(
            [row["grand_prix"] for row in saved["rounds"]],
            result["grand_prix_order"],
        )
        self.assertTrue(all(len(row["classification"]) == 18 for row in saved["rounds"]))


    def test_explicit_openf1_session_weather_reaches_the_v91_race_config(self):
        from types import SimpleNamespace
        from unittest.mock import patch

        payload = synthetic_complete_input()
        payload["season_name"] = "Saison météo explicite 2027"
        payload["rounds"][0].pop("air_temp_c")
        payload["rounds"][0].pop("track_temp_c")
        payload["rounds"][0]["openf1_session_key"] = 9662
        seen = {}
        def weather_provider(session_key):
            seen["session_key"] = session_key
            return {"air_temp_c": 26.8, "track_temp_c": 31.3}

        def fake_runner(plans, destination, plan_adjuster=None):
            seen["plans"] = tuple(plans)
            path = Path(destination)
            path.write_text(json.dumps({
                "completed_grands_prix": 18,
                "grand_prix_order": [plan.gp for plan in plans],
            }), encoding="utf-8")
            return SimpleNamespace(dashboard_path=path)

        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            with patch(
                "V119.f1_season_launcher_v119.run_and_publish_season_v110",
                side_effect=fake_runner,
            ):
                result = launch_season_v119(
                    payload, target, weather_provider=weather_provider
                )

        self.assertEqual(result["completed_grands_prix"], 18)
        self.assertEqual(seen["session_key"], 9662)
        self.assertEqual(seen["plans"][0].config.weather.air_temp_c, 26.8)
        self.assertEqual(seen["plans"][0].config.weather.track_temp_c, 31.3)
        self.assertNotIn("air_temp_c", payload["rounds"][0])


    def test_auto_resolve_payload_flag_uses_gp_and_reference_year_providers(self):
        payload = synthetic_complete_input()
        payload["season_name"] = "Saison météo auto 2027"
        payload["openf1_auto_resolve"] = True
        payload["rounds"][0].pop("air_temp_c")
        payload["rounds"][0].pop("track_temp_c")
        payload["rounds"][0].pop("pit_lane_loss_s")
        payload["rounds"][0]["openf1_reference_year"] = 2024
        calls = {"weather": [], "pit_pool": []}
        def weather_provider(target):
            calls["weather"].append(target)
            return {"air_temp_c": 25.0, "track_temp_c": 35.0}
        def pit_pool_provider(gp, years):
            calls["pit_pool"].append((gp, years))
            return {"pit_lane_loss_s": 20.0}
        plans, _ = prepare_season_plans_v119(
            payload,
            weather_provider=weather_provider,
            pit_lane_pool_provider=pit_pool_provider,
        )
        self.assertEqual(calls["weather"], [{"gp": "Abu Dhabi", "reference_year": 2024}])
        self.assertEqual(calls["pit_pool"], [("Abu Dhabi", (2024, 2025, 2026))])
        self.assertEqual(plans[0].config.weather.air_temp_c, 25.0)
        self.assertEqual(plans[0].config.weather.track_temp_c, 35.0)
        self.assertEqual(plans[0].config.pit_lane_loss_s, 20.0)
        self.assertNotIn("air_temp_c", payload["rounds"][0])
        self.assertNotIn("pit_lane_loss_s", payload["rounds"][0])

    def test_explicit_openf1_session_pit_lane_transit_reaches_v91_without_double_count(self):
        from types import SimpleNamespace
        from unittest.mock import patch

        payload = synthetic_complete_input()
        payload["rounds"][0].pop("pit_lane_loss_s")
        payload["rounds"][0]["openf1_session_key"] = 9662
        seen = {}
        def pit_lane_provider(session_key):
            seen["session_key"] = session_key
            return {"pit_lane_loss_s": 19.75}

        def fake_runner(plans, destination, plan_adjuster=None):
            seen["plans"] = tuple(plans)
            path = Path(destination)
            path.write_text(json.dumps({
                "completed_grands_prix": 18,
                "grand_prix_order": [plan.gp for plan in plans],
            }), encoding="utf-8")
            return SimpleNamespace(dashboard_path=path)

        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            with patch(
                "V119.f1_season_launcher_v119.run_and_publish_season_v110",
                side_effect=fake_runner,
            ):
                result = launch_season_v119(
                    payload, target, pit_lane_provider=pit_lane_provider
                )

        self.assertEqual(result["completed_grands_prix"], 18)
        self.assertEqual(seen["session_key"], 9662)
        self.assertEqual(seen["plans"][0].config.pit_lane_loss_s, 19.75)
        self.assertNotIn("pit_lane_loss_s", payload["rounds"][0])

if __name__ == "__main__":
    unittest.main()


    def test_missing_race_fuel_is_calculated_per_driver_before_the_runner_and_explicit_fuel_is_preserved(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from V282.tactical_profile_source_audit_v282 import plan_race_fuel_v282

        payload = synthetic_complete_input()
        explicit_driver = payload["drivers"][0]["driver"]
        explicit_value = payload["drivers"][0]["initial_fuel_kg"]
        for item in payload["drivers"][1:]:
            item.pop("initial_fuel_kg")
        original = json.loads(json.dumps(payload))
        captured = {}

        def fake_runner(plans, destination):
            captured["plans"] = tuple(plans)
            Path(destination).write_text(json.dumps({
                "completed_grands_prix": 18,
                "grand_prix_order": [plan.gp for plan in plans],
                "rounds": [{"classification": [{} for _ in range(18)]} for _ in plans],
            }), encoding="utf-8")
            return SimpleNamespace(dashboard_path=Path(destination))

        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            with patch("V119.f1_season_launcher_v119.run_and_publish_season_v110", side_effect=fake_runner):
                result = launch_season_v119(payload, target)

        self.assertEqual(payload, original)
        self.assertEqual(result["fuel_calculated_driver_count"], 17)
        self.assertEqual(len(captured["plans"]), 18)
        for plan in captured["plans"]:
            for car in plan.cars:
                if car.profile.driver == explicit_driver:
                    self.assertEqual(car.initial_fuel_kg, explicit_value)
                else:
                    expected = plan_race_fuel_v282(plan.config, car.profile.tactics)["initial_fuel_kg"]
                    self.assertEqual(car.initial_fuel_kg, expected)
                    self.assertGreater(car.initial_fuel_kg, 0.1)


        from types import SimpleNamespace
        from unittest.mock import patch

        payload = synthetic_complete_input()
        payload["rounds"][0].pop("pit_lane_loss_s")
        payload["rounds"][0]["openf1_session_key"] = 9662
        seen = {}
        def pit_lane_provider(session_key):
            seen["session_key"] = session_key
            return {"pit_lane_loss_s": 19.75}

        def fake_runner(plans, destination, plan_adjuster=None):
            seen["plans"] = tuple(plans)
            path = Path(destination)
            path.write_text(json.dumps({
                "completed_grands_prix": 18,
                "grand_prix_order": [plan.gp for plan in plans],
            }), encoding="utf-8")
            return SimpleNamespace(dashboard_path=path)

        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            with patch(
                "V119.f1_season_launcher_v119.run_and_publish_season_v110",
                side_effect=fake_runner,
            ):
                result = launch_season_v119(
                    payload, target, pit_lane_provider=pit_lane_provider
                )

        self.assertEqual(result["completed_grands_prix"], 18)
        self.assertEqual(seen["session_key"], 9662)
        self.assertEqual(seen["plans"][0].config.pit_lane_loss_s, 19.75)
        self.assertNotIn("pit_lane_loss_s", payload["rounds"][0])

if __name__ == "__main__":
    unittest.main()


    def test_missing_race_fuel_is_calculated_per_driver_before_the_runner_and_explicit_fuel_is_preserved(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from V282.tactical_profile_source_audit_v282 import plan_race_fuel_v282

        payload = synthetic_complete_input()
        explicit_driver = payload["drivers"][0]["driver"]
        explicit_value = payload["drivers"][0]["initial_fuel_kg"]
        for item in payload["drivers"][1:]:
            item.pop("initial_fuel_kg")
        original = json.loads(json.dumps(payload))
        captured = {}

        def fake_runner(plans, destination):
            captured["plans"] = tuple(plans)
            Path(destination).write_text(json.dumps({
                "completed_grands_prix": 18,
                "grand_prix_order": [plan.gp for plan in plans],
                "rounds": [{"classification": [{} for _ in range(18)]} for _ in plans],
            }), encoding="utf-8")
            return SimpleNamespace(dashboard_path=Path(destination))

        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            with patch("V119.f1_season_launcher_v119.run_and_publish_season_v110", side_effect=fake_runner):
                result = launch_season_v119(payload, target)

        self.assertEqual(payload, original)
        self.assertEqual(result["fuel_calculated_driver_count"], 17)
        self.assertEqual(len(captured["plans"]), 18)
        for plan in captured["plans"]:
            for car in plan.cars:
                if car.profile.driver == explicit_driver:
                    self.assertEqual(car.initial_fuel_kg, explicit_value)
                else:
                    expected = plan_race_fuel_v282(plan.config, car.profile.tactics)["initial_fuel_kg"]
                    self.assertEqual(car.initial_fuel_kg, expected)
                    self.assertGreater(car.initial_fuel_kg, 0.1)

