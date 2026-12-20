import tempfile
import unittest
from pathlib import Path

from f1_safety_car_season_v103 import run_safety_car_season_v103
from f1_season_runner_v110 import run_and_publish_season_v110
from f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
from f1_season_plan_builder_v117 import build_season_plans_v117
from fixtures_v117 import synthetic_complete_input


class V117SeasonPlanBuilderTests(unittest.TestCase):
    def test_builds_18_explicit_plans_and_runs_through_v103_v110(self):
        plans = build_season_plans_v117(synthetic_complete_input())
        self.assertEqual(len(plans), 18)
        self.assertEqual(plans[0].gp, "Abu Dhabi")
        self.assertEqual(plans[-1].gp, "Chine")
        self.assertEqual(len(plans[0].cars), 18)
        self.assertEqual(plans[0].safety_car_plan.deploy_lap, 2)
        # The real 2024 source archive is attached as descriptive metadata only.
        if (Path(__file__).resolve().parents[1] / "data" / "openf1-race-2024-reference.json").is_file():
            self.assertEqual(plans[0].historical_reference["gp"], "Abu Dhabi")
            self.assertEqual(plans[10].historical_reference["status"], "no_2024_historical_reference")
        with tempfile.TemporaryDirectory() as folder:
            out = run_and_publish_season_v110(plans, Path(folder) / "season.json")
            self.assertEqual(out.season.championship.completed_grands_prix, 18)
            self.assertTrue((Path(folder) / "season.json").is_file())
            published = __import__("json").loads((Path(folder) / "season.json").read_text(encoding="utf-8"))
            if (Path(__file__).resolve().parents[1] / "data" / "openf1-race-2024-reference.json").is_file():
                self.assertEqual(out.season.historical_references[0]["gp"], "Abu Dhabi")
                self.assertEqual(published["rounds_with_historical_reference"], 16)
                self.assertEqual(published["rounds"][0]["historical_reference"]["gp"], "Abu Dhabi")
                self.assertEqual(published["rounds"][10]["historical_reference"]["status"], "no_2024_historical_reference")

    def test_rejects_missing_driver_inputs(self):
        payload = synthetic_complete_input()
        payload["drivers"] = payload["drivers"][:-1]
        with self.assertRaisesRegex(ValueError, "18 explicit driver"):
            build_season_plans_v117(payload)

    def test_rejects_missing_second_compound(self):
        payload = synthetic_complete_input()
        payload["rounds"][0]["pit_plans"] = []
        with self.assertRaisesRegex(ValueError, "two slick compounds"):
            build_season_plans_v117(payload)

    def test_rejects_calendar_order_mismatch(self):
        payload = synthetic_complete_input()
        payload["rounds"][1]["gp"] = "Monza"
        with self.assertRaisesRegex(ValueError, "round order mismatch"):
            build_season_plans_v117(payload)

    def test_rejects_invalid_safety_car_schedule(self):
        payload = synthetic_complete_input()
        payload["rounds"][0]["safety_car"]["restart_lap"] = 4
        with self.assertRaises((ValueError, TypeError)):
            build_season_plans_v117(payload)


if __name__ == "__main__":
    unittest.main()
