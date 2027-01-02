import csv
import unittest
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_integrated_race_engine_v91 import (
    RaceCarV91, RaceConfigV91, PitPlanV91, simulate_integrated_race_v91,
)
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_event_driven_race_engine_v101 import simulate_event_driven_race_v101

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
        race_laps=4,
        circuit=CircuitProfile("V101 synthetic event test", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        safety_car_laps=tuple(safety_car_laps),
        pit_plans=tuple(PitPlanV91(2, car.car_id, "Soft") for car in cars),
        seed=20261220,
    )


class V101EventDrivenEngineTests(unittest.TestCase):
    def test_event_source_changes_physics_during_race_loop(self):
        cars = grid()
        observed = []

        def control(lap, previous_standings):
            observed.append((lap, len(previous_standings)))
            return lap in (2, 3)

        result = simulate_event_driven_race_v101(cars, config(cars), control)
        self.assertEqual(observed, [(1, 0), (2, 18), (3, 18), (4, 18)])
        self.assertEqual(len(result.final_standings), 18)
        self.assertEqual(len(result.physics_ledger), 4 * 18)
        for row in result.physics_ledger:
            self.assertEqual(row.safety_car, row.lap in (2, 3))

    def test_no_event_source_preserves_v91_static_schedule_behavior(self):
        cars = grid()
        cfg = config(cars, safety_car_laps=(2, 3))
        legacy = simulate_integrated_race_v91(cars, cfg)
        additive = simulate_event_driven_race_v101(cars, cfg)
        self.assertEqual(
            [(row.lap, row.car_id, row.safety_car) for row in additive.physics_ledger],
            [(row.lap, row.car_id, row.safety_car) for row in legacy.physics_ledger],
        )
        # V101 intentionally applies the finish-phase rule: each driver is
        # classified at their first line crossing after the leader finishes.
        # In this close-pace four-lap case, all 18 drivers complete lap four.
        additive_by_car = {row.car_id: row for row in additive.final_standings}
        legacy_by_car = {row.car_id: row for row in legacy.final_standings}
        self.assertEqual(set(additive_by_car), set(legacy_by_car))
        # Two cars can be tied at the displayed precision; compare each car's
        # physical finish time rather than imposing a tie-break order.
        for car_id in legacy_by_car:
            self.assertAlmostEqual(
                additive_by_car[car_id].elapsed_s,
                legacy_by_car[car_id].elapsed_s,
                delta=0.005,
            )
        self.assertTrue(all(row.completed_laps == cfg.race_laps
                            for row in additive.final_standings))

    def test_late_restart_adds_exactly_three_physical_laps_for_all_cars(self):
        cars = grid()
        seen = []

        def control(lap, previous_standings):
            seen.append((lap, len(previous_standings)))
            if lap == 4:
                from types import SimpleNamespace
                return SimpleNamespace(active=True, restart_laps=3)
            return False

        result = simulate_event_driven_race_v101(cars, config(cars), control)
        self.assertEqual([lap for lap, _ in seen], list(range(1, 8)))
        self.assertEqual(len(result.physics_ledger), 7 * 18)
        self.assertEqual({row.lap for row in result.physics_ledger}, set(range(1, 8)))
        self.assertEqual(len(result.final_standings), 18)
        self.assertTrue(all(row.completed_laps == 7 for row in result.final_standings))

    def test_manual_restart_start_penalty_is_applied_only_to_player(self):
        from types import SimpleNamespace
        cars = grid()
        player_id = cars[0].car_id

        def run(start_delay):
            def control(lap, previous_standings):
                if lap == 4:
                    return SimpleNamespace(active=True, restart_laps=3)
                if lap == 5:
                    return SimpleNamespace(
                        active=False, restart_grid=True,
                        start_delay_s=start_delay, start_car_id=player_id,
                    )
                return False
            return simulate_event_driven_race_v101(cars, config(cars), control)

        baseline = run(0.0)
        penalized = run(1.5)
        baseline_lap = {row.car_id: row for row in baseline.lap_standings if row.lap == 5}
        penalized_lap = {row.car_id: row for row in penalized.lap_standings if row.lap == 5}
        self.assertEqual(set(baseline_lap), set(penalized_lap))
        for car_id in baseline_lap:
            expected = 1.5 if car_id == player_id else 0.0
            self.assertAlmostEqual(
                penalized_lap[car_id].elapsed_s - baseline_lap[car_id].elapsed_s,
                expected, places=9,
            )

    def test_event_source_must_return_boolean(self):
        cars = grid()
        with self.assertRaisesRegex(ValueError, "must return a boolean"):
            simulate_event_driven_race_v101(cars, config(cars), lambda lap, snapshot: 1)

    def test_three_lap_restart_requires_active_safety_car(self):
        cars = grid()

        def invalid_decision(lap, snapshot):
            if lap == 4:
                from types import SimpleNamespace
                return SimpleNamespace(active=False, restart_laps=3)
            return False

        with self.assertRaisesRegex(ValueError, "requires an active Safety Car"):
            simulate_event_driven_race_v101(cars, config(cars), invalid_decision)


if __name__ == "__main__":
    unittest.main()
