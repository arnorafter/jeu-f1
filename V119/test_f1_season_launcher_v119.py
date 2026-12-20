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
