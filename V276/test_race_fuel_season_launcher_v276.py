import json
import tempfile
import unittest
from pathlib import Path
from fixtures_v117 import synthetic_complete_input
from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
from V276.race_fuel_season_launcher_v276 import launch_season_with_race_fuel_v276

class V276RaceFuelSeasonLauncherTests(unittest.TestCase):
    def _payload(self):
        season = synthetic_complete_input()
        profiles = load_driver_profiles_v116()
        fuel_rounds = []
        for round_index, round_input in enumerate(season["rounds"]):
            fuel_rounds.append({
                "gp": round_input["gp"],
                "reserve_kg_by_driver": {p.driver: float(round_index + 1) for p in profiles},
                "engine_mode_by_driver_lap": {
                    p.driver: {lap: ("Economy" if lap % 2 else "Normal")
                               for lap in range(1, round_input["race_laps"] + 1)}
                    for p in profiles
                },
            })
        return {"schema_version": 1, "season": season, "race_fuel": fuel_rounds}

    def test_launches_and_publishes_all_18_gps_with_explicit_fuel(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            result = launch_season_with_race_fuel_v276(self._payload(), target)
            saved = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(result["status"], "completed")
        self.assertTrue(result["simulation_started"])
        self.assertEqual(result["completed_grands_prix"], 18)
        self.assertEqual(result["driver_count"], 18)
        self.assertEqual(saved["completed_grands_prix"], 18)
        self.assertEqual(len(saved["rounds"]), 18)
        self.assertTrue(all(len(item["classification"]) == 18 for item in saved["rounds"]))


    def test_launches_all_18_gps_with_five_ai_rival_teams_and_explicit_fuel(self):
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
        from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
        payload = self._payload()
        season = payload["season"]
        season["player_team"] = "Ferrari"
        season["opponent_ai_enabled"] = True
        season["opponent_ai_seed"] = 2027
        player_drivers = [
            profile.driver for profile in load_driver_profiles_v116()
            if profile.team == "Ferrari"
        ]
        parameters = (
            "front_wing", "rear_wing", "ride_height", "engine_race_mode",
            "engine_qualifying_mode", "suspension", "brake_balance", "differential",
        )
        season["player_setups_by_gp"] = {
            gp: {
                driver: {parameter: 50 for parameter in parameters}
                for driver in player_drivers
            }
            for gp in OFFICIAL_GPS
        }
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            result = launch_season_with_race_fuel_v276(payload, target)
            saved = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(result["completed_grands_prix"], 18)
        self.assertEqual(result["opponent_ai"]["rival_team_count"], 5)
        self.assertEqual(result["opponent_ai"]["rival_driver_count"], 15)
        self.assertEqual(saved["completed_grands_prix"], 18)
        self.assertTrue(all(len(item["classification"]) == 18 for item in saved["rounds"]))

    def test_missing_fuel_input_blocks_before_creating_dashboard(self):
        payload = self._payload()
        payload["race_fuel"].pop()
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            with self.assertRaisesRegex(ValueError, "all 18 Grand Prix"):
                launch_season_with_race_fuel_v276(payload, target)
            self.assertFalse(target.exists())

    def test_existing_dashboard_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            target.write_text('{"previous_season": true}', encoding="utf-8")
            with self.assertRaisesRegex(FileExistsError, "already exists"):
                launch_season_with_race_fuel_v276(self._payload(), target)
            self.assertEqual(json.loads(target.read_text(encoding="utf-8")), {"previous_season": True})

if __name__ == "__main__":
    unittest.main()
