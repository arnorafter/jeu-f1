import unittest

from f1_integrated_race_engine_v91 import RaceConfigV91, PitPlanV91
from f1_race_physics_v40 import CircuitProfile
from f1_integrated_race_v93 import simulate_integrated_race_v93
from test_f1_integrated_race_v93 import official_cars
from f1_tyre_strategy_v94 import (
    PRACTICE_SLICK_SETS_V94,
    RACE_SLICK_SETS_PER_DRIVER_V94,
    WEEKEND_SLICK_SETS_V94,
    WEEKEND_INTERMEDIATE_SETS_PER_DRIVER_V94,
    WEEKEND_WET_SETS_PER_DRIVER_V94,
    validate_dry_strategy_v94,
)


class V94DryStrategyValidationTests(unittest.TestCase):
    def config(self, cars, stops=1, compounds=("Soft", "Hard"), enabled=True):
        plans = []
        for car in cars:
            for index in range(stops):
                plans.append(PitPlanV91(index + 2, car.car_id, compounds[index % len(compounds)]))
        return RaceConfigV91(
            race_laps=stops + 3,
            circuit=CircuitProfile("V94 validation", 5.0),
            pit_plans=tuple(plans),
            require_two_slick_compounds=enabled,
        )

    def test_weekend_inventory_reserves_two_sets_for_practice(self):
        self.assertEqual(WEEKEND_SLICK_SETS_V94, 6)
        self.assertEqual(PRACTICE_SLICK_SETS_V94, 2)
        self.assertEqual(RACE_SLICK_SETS_PER_DRIVER_V94, 4)
        self.assertEqual(WEEKEND_INTERMEDIATE_SETS_PER_DRIVER_V94, 3)
        self.assertEqual(WEEKEND_WET_SETS_PER_DRIVER_V94, 3)

    def test_accepts_up_to_four_race_sets_and_two_compounds(self):
        cars = official_cars()
        result = validate_dry_strategy_v94(cars, self.config(cars, stops=3))
        self.assertEqual(len(result.allocations), 18)
        self.assertTrue(all(row.race_sets == 4 for row in result.allocations))
        self.assertTrue(all(len(row.compounds) >= 2 for row in result.allocations))
        self.assertTrue(all(row.intermediate_sets_available == 3 for row in result.allocations))
        self.assertTrue(all(row.wet_sets_available == 3 for row in result.allocations))

    def test_rejects_more_than_four_race_sets(self):
        cars = official_cars()
        with self.assertRaisesRegex(ValueError, "maximum is 4"):
            validate_dry_strategy_v94(cars, self.config(cars, stops=4))

    def test_rejects_strategy_using_only_one_compound(self):
        cars = official_cars()
        config = self.config(cars, stops=1, compounds=("Medium",))
        with self.assertRaisesRegex(ValueError, "at least two slick compounds"):
            validate_dry_strategy_v94(cars, config)

    def test_rejects_disabling_frozen_compound_rule(self):
        cars = official_cars()
        with self.assertRaisesRegex(ValueError, "cannot be disabled"):
            validate_dry_strategy_v94(cars, self.config(cars, enabled=False))

    def test_rejects_unknown_car_and_duplicate_stop(self):
        cars = official_cars()
        config = self.config(cars)
        unknown = RaceConfigV91(
            race_laps=4, circuit=config.circuit,
            pit_plans=(PitPlanV91(2, "UNKNOWN", "Soft"),),
        )
        with self.assertRaisesRegex(ValueError, "unknown car"):
            validate_dry_strategy_v94(cars, unknown)
        duplicate = RaceConfigV91(
            race_laps=4, circuit=config.circuit,
            pit_plans=tuple(
                [PitPlanV91(2, c.car_id, "Soft") for c in cars]
                + [PitPlanV91(2, cars[0].car_id, "Hard")]
            ),
        )
        with self.assertRaisesRegex(ValueError, "duplicate pit plan"):
            validate_dry_strategy_v94(cars, duplicate)

    def test_v93_rejects_invalid_allocation_before_physics(self):
        cars = official_cars()
        config = self.config(cars, stops=4)
        with self.assertRaisesRegex(ValueError, "maximum is 4"):
            simulate_integrated_race_v93(cars, config, "Abu Dhabi")


if __name__ == "__main__":
    unittest.main()
