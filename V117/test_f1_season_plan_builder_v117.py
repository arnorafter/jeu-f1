import tempfile
import unittest
from pathlib import Path

from f1_safety_car_season_v103 import run_safety_car_season_v103
from f1_season_runner_v110 import run_and_publish_season_v110
from f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
from f1_season_plan_builder_v117 import build_season_plans_v117


def synthetic_complete_input():
    drivers = [
        {
            "driver": profile.driver,
            "base_lap_time_s": 91.0 + index * 0.01,
            "initial_fuel_kg": 110.0,
            "starting_compound": "Medium",
            "crew_skill": 70,
            "pace_variation_s": 0.0,
        }
        for index, profile in enumerate(load_driver_profiles_v116())
    ]
    rounds = []
    for index, gp in enumerate((
        "Abu Dhabi", "Mexico", "Canada", "Brazil", "Australia", "Silverstone",
        "Monza", "Imola", "Espagne", "Autriche", "Hockenheim", "Nürburgring",
        "Zandvoort", "Japon", "Belgique", "Bahreïn", "États-Unis", "Chine",
    )):
        rounds.append({
            "gp": gp, "race_laps": 5, "air_temp_c": 22.0,
            "track_temp_c": 30.0, "pit_lane_loss_s": 18.0, "seed": 20261220 + index,
            "pit_plans": [
                {"driver": profile.driver, "lap": 2, "compound": "Soft"}
                for profile in load_driver_profiles_v116()
            ],
            "safety_car": (
                {"deploy_lap": 2, "queue_lap": 3, "release_lapped_cars": True,
                 "call_in_lap": 4, "restart_lap": 5}
                if index == 0 else None
            ),
        })
    return {"schema_version": 1, "drivers": drivers, "rounds": rounds}


class V117SeasonPlanBuilderTests(unittest.TestCase):
    def test_builds_18_explicit_plans_and_runs_through_v103_v110(self):
        plans = build_season_plans_v117(synthetic_complete_input())
        self.assertEqual(len(plans), 18)
        self.assertEqual(plans[0].gp, "Abu Dhabi")
        self.assertEqual(plans[-1].gp, "Chine")
        self.assertEqual(len(plans[0].cars), 18)
        self.assertEqual(plans[0].safety_car_plan.deploy_lap, 2)
        with tempfile.TemporaryDirectory() as folder:
            out = run_and_publish_season_v110(plans, Path(folder) / "season.json")
            self.assertEqual(out.season.championship.completed_grands_prix, 18)
            self.assertTrue((Path(folder) / "season.json").is_file())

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
