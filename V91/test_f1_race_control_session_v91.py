"""V91 end-to-end lap-state and Safety Car lapped-car integration tests."""
import csv
import unittest
from dataclasses import replace
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_integrated_race_engine_v91 import (
    RaceCarV91, RaceConfigV91, simulate_integrated_race_v91,
)
from f1_race_control_session_v91 import RaceControlSessionV91

ROOT = Path(__file__).parent


def cars_with_one_slow_driver():
    with (ROOT / "V53_official_driver_roster.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    cars = []
    for i, row in enumerate(rows, 1):
        profile = DriverProfileV51.from_mapping(row)
        cars.append(RaceCarV91(
            car_id=f"CAR-{i:02d}", profile=profile,
            base_lap_time_s=180.0 if i == 18 else 90.0 + (i % 5) * 0.05,
            initial_fuel_kg=30.0, starting_compound="Medium",
            crew_skill=70, pace_variation_s=0.0,
        ))
    return cars


class V91EndToEndTests(unittest.TestCase):
    def setUp(self):
        self.cars = cars_with_one_slow_driver()
        self.config = RaceConfigV91(
            race_laps=6,
            circuit=CircuitProfile("Synthetic lap-state validation circuit", 5.0),
            weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
            safety_car_laps=(3,),
            require_two_slick_compounds=False,
            seed=20261219,
        )
        self.result = simulate_integrated_race_v91(self.cars, self.config)

    def test_completed_laps_are_individual_not_shared_simulation_index(self):
        snapshot = [r for r in self.result.lap_standings if r.lap == 3]
        self.assertEqual(len(snapshot), 18)
        leader = snapshot[0]
        slow = next(r for r in snapshot if r.car_id == "CAR-18")
        self.assertEqual(leader.completed_laps, 3)
        self.assertEqual(slow.completed_laps, 1)
        self.assertEqual(leader.position, 1)
        self.assertGreater(slow.position, 1)

    def test_completed_lap_counts_never_exceed_leader_or_regress(self):
        by_car = {}
        for row in self.result.lap_standings:
            by_car.setdefault(row.car_id, []).append(row)
            self.assertLessEqual(row.completed_laps, row.lap)
        for rows in by_car.values():
            counts = [r.completed_laps for r in rows]
            self.assertEqual(counts, sorted(counts))

    def test_safety_car_lapped_release_uses_real_engine_lap_state(self):
        session = RaceControlSessionV91()
        deployed = session.deploy(self.result, 3)
        self.assertEqual(deployed.phase.value, "DEPLOYED")
        queued = session.form_queue(self.result, 3)
        self.assertEqual(queued.phase.value, "QUEUED")
        self.assertIn("CAR-18", queued.lapped_car_ids)
        released = session.release_lapped_cars(self.result, 3, enabled=True)
        self.assertIn("CAR-18", released.released_lapped_car_ids)
        self.assertFalse(released.overtaking_allowed)


    def test_close_trailing_car_is_not_misclassified_as_lapped(self):
        cars = cars_with_one_slow_driver()
        cars[-1] = replace(cars[-1], base_lap_time_s=90.2)
        config = RaceConfigV91(
            race_laps=3,
            circuit=CircuitProfile("Synthetic close-gap circuit", 5.0),
            weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
            safety_car_laps=(3,),
            require_two_slick_compounds=False,
            seed=20261219,
        )
        result = simulate_integrated_race_v91(cars, config)
        session = RaceControlSessionV91()
        session.deploy(result, 3)
        queued = session.form_queue(result, 3)
        self.assertEqual(queued.lapped_car_ids, ())
        snapshot = RaceControlSessionV91.snapshot(result, 3)
        leader_progress = max(row.progress_laps for row in snapshot)
        trailing_progress = min(row.progress_laps for row in snapshot)
        self.assertLess(leader_progress - trailing_progress, 1.0)

    def test_release_decision_is_explicit_and_can_hold_lapped_cars(self):
        session = RaceControlSessionV91()
        session.deploy(self.result, 3)
        session.form_queue(self.result, 3)
        held = session.release_lapped_cars(self.result, 3, enabled=False)
        self.assertIn("CAR-18", held.lapped_car_ids)
        self.assertEqual(held.released_lapped_car_ids, ())

    def test_restart_requires_call_in_after_queue_and_release(self):
        session = RaceControlSessionV91()
        session.deploy(self.result, 3)
        session.form_queue(self.result, 3)
        session.release_lapped_cars(self.result, 3, enabled=True)
        called = session.call_in(self.result, 4)
        self.assertEqual(called.phase.value, "SC_IN_THIS_LAP")
        restarted = session.restart(self.result, 5)
        self.assertEqual(restarted.phase.value, "RESTARTED")
        self.assertTrue(restarted.overtaking_allowed)


if __name__ == "__main__":
    unittest.main(verbosity=2)
