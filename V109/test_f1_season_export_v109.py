import json
import tempfile
import unittest
from pathlib import Path

from f1_safety_car_season_v103 import run_safety_car_season_v103
from test_f1_safety_car_season_v103 import official_cars, gp_plan
from f1_season_export_v109 import export_live_season_v109


class V109LiveSeasonExportTests(unittest.TestCase):
    def test_exports_actual_v103_result_as_v104_json(self):
        cars = official_cars()
        season = run_safety_car_season_v103((
            gp_plan("Abu Dhabi", cars, True),
            gp_plan("Monza", cars, False),
        ))
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "public" / "season.json"
            result = export_live_season_v109(season, target)
            payload = json.loads(result.read_text(encoding="utf-8"))
        self.assertEqual(payload["schema_version"], 1)
        self.assertEqual(payload["completed_grands_prix"], 2)
        self.assertEqual(len(payload["rounds"][0]["classification"]), 18)
        self.assertEqual(len(payload["driver_championship"]), 18)
        self.assertEqual(len(payload["team_championship"]), 6)
        self.assertEqual(payload["safety_car_summary"]["rounds_with_safety_car"], 1)

    def test_rejects_non_json_destination(self):
        cars = official_cars()
        season = run_safety_car_season_v103((gp_plan("Abu Dhabi", cars, True),))
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, r"\.json"):
                export_live_season_v109(season, Path(folder) / "season.csv")

    def test_failed_validation_does_not_replace_existing_export(self):
        from dataclasses import replace
        cars = official_cars()
        season = run_safety_car_season_v103((gp_plan("Abu Dhabi", cars, True),))
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            target.write_text('{"previous":"intact"}', encoding="utf-8")
            invalid = replace(season, safety_car_transitions=())
            with self.assertRaisesRegex(ValueError, "transition groups"):
                export_live_season_v109(invalid, target)
            self.assertEqual(json.loads(target.read_text(encoding="utf-8")),
                             {"previous": "intact"})


if __name__ == "__main__":
    unittest.main()
