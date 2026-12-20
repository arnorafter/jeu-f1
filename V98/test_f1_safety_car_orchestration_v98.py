import csv
import unittest
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, PitPlanV91
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_safety_car_orchestration_v98 import SafetyCarPlanV98, run_controlled_race_v98

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "V91" / "V53_official_driver_roster.csv"


def official_cars():
    with ROSTER.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    return tuple(
        RaceCarV91(
            f"CAR-{index:02d}", DriverProfileV51.from_mapping(row),
            91.0 + (index % 6) * 0.04, 110.0, "Medium",
            crew_skill=70, pace_variation_s=0.0,
        )
        for index, row in enumerate(rows, 1)
    )


def race_config(cars, safety_car_laps=()):
    return RaceConfigV91(
        race_laps=6,
        circuit=CircuitProfile("V98 synthetic control test", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        safety_car_laps=tuple(safety_car_laps),
        pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in cars),
        seed=20261219,
    )


class V98SafetyCarOrchestrationTests(unittest.TestCase):
    def test_no_plan_preserves_v91_result_and_has_no_control_events(self):
        cars = official_cars()
        config = race_config(cars)
        result = run_controlled_race_v98(cars, config)
        self.assertEqual(result.safety_car_events, ())
        self.assertEqual(len(result.race.final_standings), 18)
        self.assertEqual(len(result.race.lap_standings), 6 * 18)

    def test_explicit_plan_records_all_transitions_in_order(self):
        cars = official_cars()
        config = race_config(cars, (1, 2, 3, 4))
        plan = SafetyCarPlanV98(1, 2, True, 4, 5)
        result = run_controlled_race_v98(cars, config, plan)
        self.assertEqual(
            tuple(event.action for event in result.safety_car_events),
            ("DEPLOY", "FORM_QUEUE", "RELEASE_LAPPED_CARS", "CALL_IN", "RESTART"),
        )
        self.assertEqual(
            tuple(event.frame.phase.value for event in result.safety_car_events),
            ("DEPLOYED", "QUEUED", "QUEUED", "SC_IN_THIS_LAP", "RESTARTED"),
        )
        self.assertTrue(result.safety_car_events[2].release_lapped_cars_enabled)
        self.assertTrue(all(len(event.frame.ordered_car_ids) == 18 for event in result.safety_car_events))
        self.assertEqual(len(result.race.final_standings), 18)

    def test_release_decision_false_is_preserved(self):
        cars = official_cars()
        config = race_config(cars, (1, 2, 3, 4))
        result = run_controlled_race_v98(
            cars, config, SafetyCarPlanV98(1, 2, False, 4, 5)
        )
        self.assertFalse(result.safety_car_events[2].release_lapped_cars_enabled)
        self.assertEqual(result.safety_car_events[2].frame.released_lapped_car_ids, ())

    def test_rejects_mismatched_or_invalid_schedule_before_simulation(self):
        cars = official_cars()
        with self.assertRaisesRegex(ValueError, "must match"):
            run_controlled_race_v98(
                cars, race_config(cars, (2, 3)),
                SafetyCarPlanV98(1, 2, True, 4, 5),
            )
        with self.assertRaisesRegex(ValueError, "strictly ordered"):
            SafetyCarPlanV98(2, 2, True, 4, 5).validate(6, (2, 3, 4))


if __name__ == "__main__":
    unittest.main()
