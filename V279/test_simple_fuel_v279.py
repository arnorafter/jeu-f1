import unittest
from dataclasses import replace
from types import SimpleNamespace
from f1_race_physics_v40 import PhysicsConfig, Weather
from f1_simplified_engine_inputs_v116 import build_simplified_circuit_profile_v116
from fixtures_v117 import synthetic_complete_input
from V117.f1_season_plan_builder_v117 import build_season_plans_v117
from V279.simple_fuel_rules_v279 import (
    WORST_CASE_ENGINE_MODE, plan_qualifying_fuel_v279, plan_race_fuel_v279,
    theoretical_fuel_per_lap_kg,
)
from V279.simple_fuel_season_v279 import apply_simple_race_fuel_v279

def config(laps=60):
    return SimpleNamespace(race_laps=laps, circuit=build_simplified_circuit_profile_v116("Monza"),
                           weather=Weather(), physics_config=PhysicsConfig())

class SimpleFuelRulesV279Tests(unittest.TestCase):
    def test_race_formula_is_laps_plus_two_at_maximum_consumption(self):
        race = config(60)
        result = plan_race_fuel_v279(race)
        burn = theoretical_fuel_per_lap_kg(race)
        self.assertEqual(WORST_CASE_ENGINE_MODE, "Performance")
        self.assertAlmostEqual(result["initial_fuel_kg"], 62 * burn, places=5)
        self.assertAlmostEqual(result["reserve_kg"], 2 * burn, places=5)
        self.assertEqual(result["reserve_laps"], 2)

    def test_qualifying_uses_exact_lap_count_without_extra_fuel(self):
        result = plan_qualifying_fuel_v279(config(), 4)
        self.assertAlmostEqual(result["initial_fuel_kg"], 4 * theoretical_fuel_per_lap_kg(config()), places=5)
        self.assertEqual(result["reserve_laps"], 0)

    def test_invalid_race_or_qualifying_laps_are_rejected(self):
        with self.assertRaises(ValueError): plan_race_fuel_v279(config(2))
        with self.assertRaises(ValueError): plan_qualifying_fuel_v279(config(), 0)

    def test_all_18_gp_and_18_drivers_receive_fuel_without_manual_inputs(self):
        plans = build_season_plans_v117(synthetic_complete_input())
        fuelled = apply_simple_race_fuel_v279(plans)
        self.assertEqual(len(fuelled), 18)
        for before, after in zip(plans, fuelled):
            self.assertEqual(before.gp, after.gp)
            self.assertEqual(len(after.cars), 18)
            expected = plan_race_fuel_v279(after.config)["initial_fuel_kg"]
            self.assertTrue(all(car.initial_fuel_kg == expected for car in after.cars))
            self.assertEqual([car.profile.driver for car in before.cars],
                             [car.profile.driver for car in after.cars])

    def test_season_rejects_duplicate_or_empty_car_ids(self):
        plans = list(build_season_plans_v117(synthetic_complete_input()))
        first = plans[0]
        duplicated = replace(first.cars[1], car_id=first.cars[0].car_id)
        plans[0] = replace(first, cars=(first.cars[0], duplicated, *first.cars[2:]))
        with self.assertRaisesRegex(ValueError, "distinct car_id"):
            apply_simple_race_fuel_v279(plans)

        plans = list(build_season_plans_v117(synthetic_complete_input()))
        first = plans[0]
        blank = replace(first.cars[0], car_id=" ")
        plans[0] = replace(first, cars=(blank, *first.cars[1:]))
        with self.assertRaisesRegex(ValueError, "non-empty car_id"):
            apply_simple_race_fuel_v279(plans)

    def test_full_power_all_race_and_safety_car_cannot_create_a_fuel_shortage(self):
        from f1_safety_car_season_v103 import simulate_classified_safety_car_race_v103
        plans = apply_simple_race_fuel_v279(build_season_plans_v117(synthetic_complete_input()))
        plan = plans[0]
        modes = {(car.car_id, lap): WORST_CASE_ENGINE_MODE for car in plan.cars
                 for lap in range(1, plan.config.race_laps + 1)}
        configured = replace(plan.config, engine_mode_by_car_lap=modes)
        live = simulate_classified_safety_car_race_v103(
            plan.cars, configured, plan.gp, plan.safety_car_plan, plan.historical_reference)
        ledger = live.classified.race.result.physics_ledger
        self.assertTrue(ledger)
        self.assertTrue(all(entry.fuel_after_kg >= 0 for entry in ledger))
        final = {entry.car_id: entry.fuel_after_kg for entry in ledger if entry.lap == configured.race_laps}
        self.assertEqual(len(final), 18)
        self.assertTrue(all(value >= 0 for value in final.values()))

if __name__ == "__main__":
    unittest.main()
