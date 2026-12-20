import unittest
from dataclasses import replace
from pathlib import Path
import csv

from f1_driver_ai_v51 import DriverProfileV51
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, PitPlanV91
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_safety_car_reference_v124 import SafetyCarWindowV124
from f1_safety_car_plan_bridge_v125 import build_historical_safety_car_plan_v125
from f1_safety_car_live_plan_v102 import run_planned_safety_car_race_v102
from f1_safety_car_season_v103 import GrandPrixPlanV103, run_safety_car_season_v103
from f1_safety_car_plan_bridge_v125 import attach_historical_safety_car_to_gp_v125

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "V91" / "V53_official_driver_roster.csv"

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
        circuit=CircuitProfile("V125 synthetic bridge test", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        safety_car_laps=(),
        pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in grid),
        seed=20261220,
    )

def window(start=4, end=7):
    return SafetyCarWindowV124(
        start, end, "session-2024-01", "openf1-test-sc-1",
        "SAFETY CAR DEPLOYED", "SAFETY CAR IN THIS LAP",
    )

class V125HistoricalSafetyCarBridgeTests(unittest.TestCase):
    def test_builds_exact_v99_schedule_and_v98_plan(self):
        grid = cars()
        source = config(grid)
        result = build_historical_safety_car_plan_v125(
            source, window(4, 7), queue_lap=5, release_lapped_cars=False
        )
        self.assertEqual(result.config.safety_car_laps, (4, 5, 6, 7))
        self.assertEqual(
            (result.plan.deploy_lap, result.plan.queue_lap,
             result.plan.call_in_lap, result.plan.restart_lap),
            (4, 5, 7, 8),
        )
        self.assertFalse(result.plan.release_lapped_cars)
        self.assertEqual(result.source_incident_id, "openf1-test-sc-1")
        self.assertEqual(source.safety_car_laps, ())

    def test_historical_plan_executes_in_v102_physics_for_all_18_cars(self):
        grid = cars()
        result = build_historical_safety_car_plan_v125(
            config(grid), window(4, 7), queue_lap=5, release_lapped_cars=True
        )
        race = run_planned_safety_car_race_v102(
            grid, result.config, result.plan
        )
        self.assertEqual(len(race.race.final_standings), 18)
        self.assertEqual(len(race.race.physics_ledger), 20 * 18)
        self.assertEqual(
            [(event.lap, event.action, event.active) for event in race.transitions],
            [(4, "DEPLOY", True),
             (5, "FORM_QUEUE_AND_RELEASE_LAPPED_CARS", True),
             (7, "CALL_IN", True),
             (8, "RESTART", False)],
        )
        self.assertTrue(all(
            row.safety_car == (4 <= row.lap <= 7)
            for row in race.race.physics_ledger
        ))

    def test_rejects_short_window_that_cannot_fit_existing_v98_transitions(self):
        with self.assertRaisesRegex(ValueError, "cannot be represented"):
            build_historical_safety_car_plan_v125(
                config(cars()), window(4, 5), queue_lap=4, release_lapped_cars=True
            )

    def test_rejects_call_in_on_final_lap_without_inventing_restart(self):
        with self.assertRaisesRegex(ValueError, "cannot be represented"):
            build_historical_safety_car_plan_v125(
                config(cars(), laps=7), window(3, 7), queue_lap=5, release_lapped_cars=True
            )

    def test_requires_explicit_lapped_car_decision(self):
        with self.assertRaisesRegex(ValueError, "explicit boolean"):
            build_historical_safety_car_plan_v125(
                config(cars()), window(), queue_lap=5, release_lapped_cars=None
            )

    def test_rejects_window_outside_race_distance(self):
        with self.assertRaisesRegex(ValueError, "inside race distance"):
            build_historical_safety_car_plan_v125(
                config(cars(), laps=6), window(4, 7), queue_lap=5, release_lapped_cars=True
            )

    def test_selected_v124_window_runs_through_v103_classification_and_season(self):
        grid = cars()
        original = GrandPrixPlanV103("Abu Dhabi", grid, config(grid))
        attached = attach_historical_safety_car_to_gp_v125(
            original, window(4, 7), queue_lap=5, release_lapped_cars=True
        )
        self.assertEqual(original.config.safety_car_laps, ())
        self.assertEqual(attached.config.safety_car_laps, (4, 5, 6, 7))
        self.assertIsNotNone(attached.safety_car_plan)
        season = run_safety_car_season_v103((attached,))
        self.assertEqual(season.championship.completed_grands_prix, 1)
        self.assertEqual(len(season.classified_races[0].classification), 18)
        self.assertEqual(
            [event.lap for event in season.safety_car_transitions[0]],
            [4, 5, 7, 8],
        )
        self.assertTrue(all(
            row.safety_car == (4 <= row.lap <= 7)
            for row in season.classified_races[0].race.result.physics_ledger
        ))

    def test_mapping_from_v124_json_is_supported(self):
        grid = cars()
        value = {
            "start_lap": 4, "end_lap": 7,
            "source_session_key": "s-1", "incident_id": "sc-1",
            "deployment_message": "SAFETY CAR DEPLOYED",
            "call_in_message": "SAFETY CAR IN THIS LAP",
        }
        result = build_historical_safety_car_plan_v125(
            config(grid), value, queue_lap=5, release_lapped_cars=False
        )
        self.assertEqual(result.source_session_key, "s-1")

if __name__ == "__main__":
    unittest.main(verbosity=2)
