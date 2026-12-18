import csv
import unittest
from pathlib import Path

from f1_driver_ai_v51 import DriverProfileV51
from f1_race_physics_v40 import CircuitProfile, Weather
from f1_integrated_race_engine_v86 import (
    PitPlanV86, RaceCarV86, RaceConfigV86, simulate_integrated_race_v86,
)

ROOT = Path(__file__).parent


def official_cars():
    with (ROOT / "V53_official_driver_roster.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    cars = []
    for i, row in enumerate(rows, 1):
        profile = DriverProfileV51.from_mapping(row)
        cars.append(RaceCarV86(
            car_id=f"CAR-{i:02d}", profile=profile,
            base_lap_time_s=90.0 + (i % 6) * 0.08,
            initial_fuel_kg=30.0, starting_compound="Medium",
            crew_skill=70, pace_variation_s=0.0,
        ))
    return cars


def config(cars, **overrides):
    values = dict(
        race_laps=6,
        circuit=CircuitProfile("Synthetic dry test circuit", 5.0),
        weather=Weather(air_temp_c=22.0, track_temp_c=30.0),
        pit_lane_loss_s=18.0,
        pit_plans=tuple(PitPlanV86(3, c.car_id, "Soft") for c in cars),
        safety_car_laps=(2,),
        seed=20261219,
    )
    values.update(overrides)
    return RaceConfigV86(**values)


class IntegratedRaceEngineV86Tests(unittest.TestCase):
    def test_runs_full_official_18_driver_grid_and_lap_ledger(self):
        cars = official_cars()
        result = simulate_integrated_race_v86(cars, config(cars))
        self.assertEqual(len(result.final_standings), 18)
        self.assertEqual(len(result.lap_standings), 18 * 6)
        self.assertEqual(len(result.decisions), 18 * 6)
        self.assertEqual(len(result.physics_ledger), 18 * 6)
        self.assertEqual(len(result.pit_events), 18)
        self.assertEqual({x.driver for x in result.final_standings}, {c.profile.driver for c in cars})

    def test_each_car_advances_tyre_fuel_and_all_four_engine_components(self):
        cars = official_cars()
        result = simulate_integrated_race_v86(cars, config(cars))
        first = result.physics_ledger[0]
        last = next(x for x in result.physics_ledger if x.car_id == first.car_id and x.lap == 6)
        self.assertLess(last.fuel_after_kg, first.fuel_before_kg)
        self.assertGreater(last.tyre_wear_after, first.tyre_wear_before)
        self.assertEqual(set(last.engine_health), {"ICE", "Turbo", "MGU-K", "ECU"})
        self.assertLess(last.weighted_engine_health, 100.0)

    def test_safety_car_flag_reaches_physics_ledger(self):
        cars = official_cars()
        result = simulate_integrated_race_v86(cars, config(cars, safety_car_laps=(2, 4)))
        self.assertTrue(all(x.safety_car for x in result.physics_ledger if x.lap in (2, 4)))
        self.assertTrue(all(not x.safety_car for x in result.physics_ledger if x.lap not in (2, 4)))

    def test_pit_lane_loss_and_stationary_change_remain_separate(self):
        cars = official_cars()
        result = simulate_integrated_race_v86(cars, config(cars))
        event = result.pit_events[0]
        self.assertEqual(event.pit_lane_loss_s, 18.0)
        self.assertAlmostEqual(event.total_loss_s, event.pit_lane_loss_s + event.tyre_change_s, places=3)
        self.assertGreaterEqual(event.tyre_change_s, 3.0)
        self.assertLessEqual(event.tyre_change_s, 6.0)

    def test_validated_two_slick_compound_rule_is_enforced(self):
        cars = official_cars()
        no_pits = config(cars, pit_plans=())
        with self.assertRaisesRegex(ValueError, "at least two slick compounds"):
            simulate_integrated_race_v86(cars, no_pits)

    def test_wet_conditions_fail_closed_until_wet_tyre_model_is_integrated(self):
        cars = official_cars()
        with self.assertRaisesRegex(ValueError, "intermediate/wet tyre physics is not integrated"):
            simulate_integrated_race_v86(cars, config(cars, rain_by_lap={4: 0.5}))

    def test_invalid_engine_mode_and_traffic_inputs_are_rejected(self):
        cars = official_cars()
        with self.assertRaisesRegex(ValueError, "engine mode"):
            simulate_integrated_race_v86(cars, config(cars, engine_mode_by_car_lap={(cars[0].car_id, 2): "Boost"}))
        with self.assertRaisesRegex(ValueError, "Traffic intensity"):
            simulate_integrated_race_v86(cars, config(cars, traffic_intensity_by_car_lap={(cars[0].car_id, 2): 1.5}))

    def test_deterministic_replay(self):
        cars = official_cars()
        cfg = config(cars)
        a = simulate_integrated_race_v86(cars, cfg)
        b = simulate_integrated_race_v86(cars, cfg)
        self.assertEqual(a.final_standings, b.final_standings)
        self.assertEqual(a.pit_events, b.pit_events)

    def test_input_engine_states_are_not_mutated(self):
        cars = official_cars()
        before = {c.car_id: dict(c.initial_engine_state.health) for c in cars}
        simulate_integrated_race_v86(cars, config(cars))
        self.assertEqual(before, {c.car_id: dict(c.initial_engine_state.health) for c in cars})

    def test_base_weather_rain_fails_closed(self):
        cars = official_cars()
        with self.assertRaisesRegex(ValueError, "intermediate/wet tyre physics is not integrated"):
            simulate_integrated_race_v86(cars, config(cars, weather=Weather(rain_intensity=0.1)))

    def test_unknown_car_in_mode_schedule_is_rejected(self):
        cars = official_cars()
        with self.assertRaisesRegex(ValueError, "engine mode"):
            simulate_integrated_race_v86(cars, config(cars, engine_mode_by_car_lap={("UNKNOWN", 2): "Normal"}))

    def test_exactly_18_cars_are_required(self):
        cars = official_cars()[:17]
        with self.assertRaisesRegex(ValueError, "exactly 18"):
            simulate_integrated_race_v86(cars, config(official_cars()))


if __name__ == "__main__":
    unittest.main(verbosity=2)