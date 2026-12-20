import csv
import unittest
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, PitPlanV91
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_safety_car_plan_bridge_v125 import (
    build_synthetic_safety_car_scenario_v125,
    run_synthetic_safety_car_scenario_v125,
)

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "runtime" / "V53_official_driver_roster.csv"


def cars():
    with ROSTER.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    return tuple(
        RaceCarV91(
            f"CAR-{i:02d}", DriverProfileV51.from_mapping(row),
            91.0 + (i % 6) * 0.04, 110.0, "Medium",
            crew_skill=70, pace_variation_s=0.0,
        )
        for i, row in enumerate(rows, 1)
    )


def config(grid, laps=20):
    return RaceConfigV91(
        race_laps=laps,
        circuit=CircuitProfile("V125 synthetic QA circuit", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        safety_car_laps=(),
        pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in grid),
        seed=20261220,
    )


class V125SyntheticSafetyCarScenarioTests(unittest.TestCase):
    def test_seed_replays_same_test_scenario(self):
        grid = cars()
        cfg = config(grid)
        a = build_synthetic_safety_car_scenario_v125(cfg, seed=1234)
        b = build_synthetic_safety_car_scenario_v125(cfg, seed=1234)
        self.assertEqual(a.plan, b.plan)
        self.assertEqual(a.config.safety_car_laps, b.config.safety_car_laps)
        self.assertIn("QA scenario only", a.note)

    def test_different_seeds_generate_varied_non_replayed_scenarios(self):
        grid = cars()
        cfg = config(grid)
        schedules = {
            build_synthetic_safety_car_scenario_v125(cfg, seed=seed).config.safety_car_laps
            for seed in range(20)
        }
        self.assertGreater(len(schedules), 1)

    def test_generated_test_scenario_executes_through_v102_for_18_cars(self):
        grid = cars()
        run = run_synthetic_safety_car_scenario_v125(
            grid, config(grid), seed=42
        )
        self.assertEqual(len(run.race.final_standings), 18)
        self.assertEqual(len(run.race.physics_ledger), 20 * 18)
        plan = run.scenario.plan
        self.assertEqual(
            [x.lap for x in run.race.physics_ledger if x.safety_car],
            [lap for lap in range(plan.deploy_lap, plan.call_in_lap + 1) for _ in range(18)],
        )
        self.assertEqual(run.race.final_standings[0].completed_laps, 20)

    def test_source_config_is_not_mutated(self):
        grid = cars()
        cfg = config(grid)
        before = cfg.safety_car_laps
        build_synthetic_safety_car_scenario_v125(cfg, seed=77)
        self.assertEqual(cfg.safety_car_laps, before)

    def test_rejects_races_too_short_for_control_sequence(self):
        grid = cars()
        with self.assertRaisesRegex(ValueError, "at least six"):
            build_synthetic_safety_car_scenario_v125(config(grid, laps=5), seed=1)

    def test_release_lapped_car_flag_is_not_claimed_as_physical_behavior(self):
        grid = cars()
        scenario = build_synthetic_safety_car_scenario_v125(config(grid), seed=9)
        self.assertFalse(scenario.plan.release_lapped_cars)
        self.assertIn("not enabled in production", scenario.note)


if __name__ == "__main__":
    unittest.main(verbosity=2)
