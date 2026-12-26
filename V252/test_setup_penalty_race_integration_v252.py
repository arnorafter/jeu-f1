from __future__ import annotations

import unittest

from V86.test_f1_integrated_race_engine_v86 import official_cars, config
from V86.f1_integrated_race_engine_v86 import simulate_integrated_race_v86
from V252.setup_penalty_race_integration_v252 import (
    SetupRaceIntegrationError, prepare_race_inputs_v252,
)
from V237.setup_penalty_engine_v237 import PARAMETER_ORDER


def selected_setups(cars):
    return {car.car_id: {parameter: 50 for parameter in PARAMETER_ORDER} for car in cars}


class SetupPenaltyRaceIntegrationV252Tests(unittest.TestCase):
    def test_resolves_all_18_setups_without_exposing_hidden_targets(self):
        cars = official_cars()
        prepared = prepare_race_inputs_v252(
            cars, config(cars), selected_setups(cars),
            gp="Monza", season=2027, weather="DRY",
        )
        self.assertEqual(len(prepared.cars), 18)
        self.assertTrue(prepared.config.require_setup_penalty)
        self.assertTrue(all(car.setup_penalty_seconds_per_lap is not None for car in prepared.cars))
        self.assertEqual(prepared.status["cars_with_approved_penalty"], 18)
        self.assertTrue(prepared.status["setup_penalty_applied_per_lap"])
        self.assertFalse(prepared.status["hidden_optima_exposed"])
        self.assertFalse(prepared.status["parameter_breakdown_exposed"])
        self.assertNotIn("hidden_optima", prepared.status)
        self.assertNotIn("penalties", prepared.status)

    def test_penalty_is_added_to_each_lap_and_cumulative_time(self):
        cars = official_cars()
        setups = selected_setups(cars)
        baseline = simulate_integrated_race_v86(cars, config(cars))
        prepared = prepare_race_inputs_v252(
            cars, config(cars), setups, gp="Monza", season=2027, weather="DRY",
        )
        raced = simulate_integrated_race_v86(prepared.cars, prepared.config)
        car_id = cars[0].car_id
        penalty = next(c.setup_penalty_seconds_per_lap for c in prepared.cars if c.car_id == car_id)
        self.assertGreater(penalty, 0)
        base_first = next(row for row in baseline.lap_standings if row.lap == 1 and row.car_id == car_id)
        raced_first = next(row for row in raced.lap_standings if row.lap == 1 and row.car_id == car_id)
        self.assertAlmostEqual(raced_first.last_lap_s - base_first.last_lap_s, penalty, places=3)
        self.assertAlmostEqual(raced_first.elapsed_s - base_first.elapsed_s, penalty, places=3)

    def test_race_cannot_start_if_required_penalty_is_missing(self):
        cars = official_cars()
        prepared = prepare_race_inputs_v252(
            cars, config(cars), selected_setups(cars),
            gp="Monza", season=2027, weather="DRY",
        )
        incomplete = list(prepared.cars)
        from dataclasses import replace
        incomplete[0] = replace(incomplete[0], setup_penalty_seconds_per_lap=None)
        with self.assertRaisesRegex(ValueError, "required for every car"):
            simulate_integrated_race_v86(tuple(incomplete), prepared.config)

    def test_missing_driver_setup_is_rejected(self):
        cars = official_cars()
        setups = selected_setups(cars)
        setups.pop(cars[-1].car_id)
        with self.assertRaisesRegex(SetupRaceIntegrationError, "every car"):
            prepare_race_inputs_v252(
                cars, config(cars), setups, gp="Monza", season=2027, weather="DRY",
            )

    def test_invalid_session_context_and_wet_physics_fail_closed(self):
        cars = official_cars()
        with self.assertRaisesRegex(SetupRaceIntegrationError, "dry-only"):
            prepare_race_inputs_v252(
                cars, config(cars), selected_setups(cars),
                gp="Monza", season=2027, weather="WET",
            )
        with self.assertRaisesRegex(SetupRaceIntegrationError, "season"):
            prepare_race_inputs_v252(
                cars, config(cars), selected_setups(cars),
                gp="Monza", season=2028, weather="DRY",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
