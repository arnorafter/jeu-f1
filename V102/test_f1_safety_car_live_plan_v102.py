import csv
import unittest
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, PitPlanV91
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_safety_car_orchestration_v98 import SafetyCarPlanV98
from f1_event_driven_race_engine_v101 import simulate_event_driven_race_v101
from f1_safety_car_live_plan_v102 import run_planned_safety_car_race_v102

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "V91" / "V53_official_driver_roster.csv"


def grid():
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


def config(cars, safety_car_laps=()):
    return RaceConfigV91(
        race_laps=5,
        circuit=CircuitProfile("V102 synthetic control test", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        safety_car_laps=tuple(safety_car_laps),
        pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in cars),
        seed=20261220,
    )


class V102LivePlanTests(unittest.TestCase):
    def setUp(self):
        self.cars = grid()
        self.plan = SafetyCarPlanV98(2, 3, True, 4, 5)

    def test_v98_plan_drives_live_lap_physics_and_transition_trace(self):
        cfg = config(self.cars, (2, 3, 4))
        result = run_planned_safety_car_race_v102(self.cars, cfg, self.plan)
        self.assertEqual(
            [(e.lap, e.action, e.active) for e in result.transitions],
            [(2, "DEPLOY", True),
             (3, "FORM_QUEUE_AND_RELEASE_LAPPED_CARS", True),
             (4, "CALL_IN", True),
             (5, "RESTART", False)],
        )
        self.assertEqual(len(result.race.physics_ledger), 5 * 18)
        for row in result.race.physics_ledger:
            self.assertEqual(row.safety_car, row.lap in (2, 3, 4))

    def test_plan_must_match_exact_physical_schedule(self):
        cfg = config(self.cars, (2, 3))
        with self.assertRaisesRegex(ValueError, "must match the explicit"):
            run_planned_safety_car_race_v102(self.cars, cfg, self.plan)

    def test_no_plan_preserves_v101_static_behavior(self):
        cfg = config(self.cars, (2, 3))
        actual = run_planned_safety_car_race_v102(self.cars, cfg, None)
        expected = simulate_event_driven_race_v101(self.cars, cfg)
        self.assertEqual(actual.transitions, ())
        self.assertEqual(
            [(r.lap, r.car_id, r.safety_car) for r in actual.race.physics_ledger],
            [(r.lap, r.car_id, r.safety_car) for r in expected.physics_ledger],
        )

    def test_invalid_transition_order_is_rejected(self):
        cfg = config(self.cars, (2, 3, 4))
        invalid = SafetyCarPlanV98(3, 2, True, 4, 5)
        with self.assertRaises(ValueError):
            run_planned_safety_car_race_v102(self.cars, cfg, invalid)


if __name__ == "__main__":
    unittest.main()
