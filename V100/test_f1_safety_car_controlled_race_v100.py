import csv
import unittest
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, PitPlanV91
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_safety_car_controlled_race_v100 import run_incident_controlled_race_v100
from f1_safety_car_orchestration_v98 import SafetyCarPlanV98
from f1_safety_car_schedule_v99 import SafetyCarIntervalV99

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "V91" / "V53_official_driver_roster.csv"


def cars():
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


def config(grid):
    return RaceConfigV91(
        race_laps=6,
        circuit=CircuitProfile("V100 synthetic composition test", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in grid),
        seed=20261220,
    )


class V100CompositionTests(unittest.TestCase):
    def test_incident_schedule_is_composed_with_explicit_v98_control(self):
        grid = cars()
        result = run_incident_controlled_race_v100(
            grid, config(grid),
            (SafetyCarIntervalV99(1, 4, "incident-A"),),
            SafetyCarPlanV98(1, 2, True, 4, 5),
        )
        self.assertEqual(len(result.race.final_standings), 18)
        self.assertEqual(
            tuple(event.action for event in result.safety_car_events),
            ("DEPLOY", "FORM_QUEUE", "RELEASE_LAPPED_CARS", "CALL_IN", "RESTART"),
        )
        self.assertEqual(len(result.race.physics_ledger), 6 * 18)
        self.assertTrue(all(row.safety_car for row in result.race.physics_ledger if row.lap <= 4))
        self.assertFalse(any(row.safety_car for row in result.race.physics_ledger if row.lap >= 5))

    def test_rejects_mismatch_between_incidents_and_control_plan(self):
        grid = cars()
        with self.assertRaisesRegex(ValueError, "must match"):
            run_incident_controlled_race_v100(
                grid, config(grid),
                (SafetyCarIntervalV99(1, 3, "incident-A"),),
                SafetyCarPlanV98(1, 2, True, 4, 5),
            )


if __name__ == "__main__":
    unittest.main()
