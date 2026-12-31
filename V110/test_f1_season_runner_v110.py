import json
import tempfile
import unittest
from pathlib import Path

from test_f1_safety_car_season_v103 import official_cars, gp_plan
from f1_season_runner_v110 import run_and_publish_season_v110


class V110ApplicationSeasonFlowTests(unittest.TestCase):
    def test_runs_and_publishes_actual_supplied_rounds_in_one_call(self):
        cars = official_cars()
        rounds = (gp_plan("Abu Dhabi", cars, True), gp_plan("Monza", cars, False))
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "site" / "season.json"
            result = run_and_publish_season_v110(rounds, target)
            payload = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(result.dashboard_path, target)
        self.assertEqual(result.season.championship.completed_grands_prix, 2)
        self.assertEqual(payload["grand_prix_order"], ["Abu Dhabi", "Monza"])
        self.assertEqual(len(payload["rounds"]), 2)
        self.assertEqual(len(payload["rounds"][0]["classification"]), 18)
        self.assertEqual(payload["safety_car_summary"]["rounds_with_safety_car"], 1)

    def test_publishes_season_after_observed_result_adjuster_runs_between_rounds(self):
        cars = official_cars()
        rounds = (gp_plan("Abu Dhabi", cars, True), gp_plan("Monza", cars, False))
        observations = []

        def adjust(plan, completed):
            observations.append((plan.gp, len(completed)))
            return plan

        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            result = run_and_publish_season_v110(
                rounds, target, plan_adjuster=adjust
            )
        self.assertEqual(observations, [("Abu Dhabi", 0), ("Monza", 1)])
        self.assertEqual(result.season.championship.completed_grands_prix, 2)

    def test_invalid_season_does_not_publish_or_replace_dashboard(self):
        cars = official_cars()
        rounds = (gp_plan("Monza", cars, False), gp_plan("Monza", cars, False))
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "season.json"
            target.write_text('{"saved":"previous"}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate Grand Prix"):
                run_and_publish_season_v110(rounds, target)
            self.assertEqual(json.loads(target.read_text(encoding="utf-8")),
                             {"saved": "previous"})

    def test_empty_season_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "at least one"):
                run_and_publish_season_v110((), Path(folder) / "season.json")


if __name__ == "__main__":
    unittest.main()
