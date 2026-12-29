import json
import tempfile
import unittest
from pathlib import Path
from fixtures_v117 import synthetic_complete_input
from V119.f1_season_launcher_v119 import launch_season_v119

class V119SeasonLauncherTests(unittest.TestCase):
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

    def test_explicit_non_ai_setups_bind_v253_penalties_for_all_18_drivers(self):
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
        from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
        payload = synthetic_complete_input()
        profiles = load_driver_profiles_v116()
        parameters = (
            "front_wing", "rear_wing", "ride_height", "engine_race_mode",
            "engine_qualifying_mode", "suspension", "brake_balance", "differential",
        )
        payload["selected_setups_by_gp"] = {
            gp: {
                profile.driver: {parameter: 50 for parameter in parameters}
                for profile in profiles
            }
            for gp in OFFICIAL_GPS
        }
        baseline_payload = synthetic_complete_input()
        with tempfile.TemporaryDirectory() as baseline_folder, tempfile.TemporaryDirectory() as setup_folder:
            baseline_target = Path(baseline_folder) / "season.json"
            setup_target = Path(setup_folder) / "season.json"
            baseline = launch_season_v119(baseline_payload, baseline_target)
            result = launch_season_v119(payload, setup_target)
            baseline_saved = json.loads(baseline_target.read_text(encoding="utf-8"))
            saved = json.loads(setup_target.read_text(encoding="utf-8"))
        self.assertEqual(result["completed_grands_prix"], 18)
        self.assertEqual(len(saved["rounds"]), 18)
        baseline_rows = {
            row["driver"]: row["elapsed_s"]
            for row in baseline_saved["rounds"][0]["classification"]
        }
        setup_rows = {
            row["driver"]: row["elapsed_s"]
            for row in saved["rounds"][0]["classification"]
        }
        self.assertEqual(set(baseline_rows), set(setup_rows))
        self.assertTrue(any(
            abs(setup_rows[driver] - baseline_rows[driver]) > 0.001
            for driver in baseline_rows
        ), "V253 setup penalties must change the actual V119 race timings")

    def test_explicit_non_ai_setup_map_must_cover_all_grands_prix(self):
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
        payload = synthetic_complete_input()
        payload["selected_setups_by_gp"] = {OFFICIAL_GPS[0]: {}}
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            with self.assertRaisesRegex(ValueError, "18 Grand Prix"):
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

if __name__ == "__main__":
    unittest.main()
