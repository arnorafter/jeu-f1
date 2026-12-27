import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
from fixtures_v117 import synthetic_complete_input
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V279.simple_fuel_rules_v279 import plan_race_fuel_v279
from V280.fuel_enabled_season_launcher_v280 import launch_season_v280

class FuelEnabledSeasonLauncherV280Tests(unittest.TestCase):
    def test_application_launcher_passes_fuelled_plans_to_real_season_runner(self):
        captured = {}
        payload = synthetic_complete_input()
        for driver in payload["drivers"]:
            driver.pop("initial_fuel_kg", None)
        original_payload = copy.deepcopy(payload)
        def fake_runner(plans, destination):
            captured["plans"] = tuple(plans)
            Path(destination).write_text(json.dumps({
                "completed_grands_prix": 18,
                "grand_prix_order": list(OFFICIAL_GPS),
                "rounds": [{"classification": [{} for _ in range(18)]} for _ in OFFICIAL_GPS],
            }), encoding="utf-8")
            return SimpleNamespace(dashboard_path=Path(destination))
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            with patch("V280.fuel_enabled_season_launcher_v280.run_and_publish_season_v110", side_effect=fake_runner):
                result = launch_season_v280(payload, target)
        self.assertEqual(payload, original_payload)
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["completed_grands_prix"], 18)
        self.assertEqual(result["driver_count"], 18)
        self.assertTrue(result["fuel_applied_before_simulation"])
        self.assertTrue(result["construction_placeholder_used_only_in_memory"])
        self.assertEqual(len(captured["plans"]), 18)
        for plan in captured["plans"]:
            expected = plan_race_fuel_v279(plan.config)["initial_fuel_kg"]
            self.assertEqual(len(plan.cars), 18)
            self.assertTrue(all(car.initial_fuel_kg == expected for car in plan.cars))

    def test_launcher_refuses_to_overwrite_an_existing_season(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            target.write_text('{"previous":true}', encoding="utf-8")
            with self.assertRaises(FileExistsError):
                launch_season_v280(synthetic_complete_input(), target)
            self.assertEqual(json.loads(target.read_text(encoding="utf-8")), {"previous": True})

if __name__ == "__main__":
    unittest.main()
