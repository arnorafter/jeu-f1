"""V225 tests: validated 18-driver roster to the existing V91 race engine."""
import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS
from V224.f1_vehicle_input_contract_v224 import build_vehicle_input_contract_v224
from V225.f1_race_grid_adapter_v225 import build_v91_race_grid_v225


def explicit_test_inputs():
    # Synthetic test fixtures only; never represented as approved F1 performance data.
    contract = build_vehicle_input_contract_v224()
    return {
        car["car_id"]: {
            "base_lap_time_s": 90.0 + index * 0.1,
            "initial_fuel_kg": 30.0,
            "starting_compound": "Medium",
        }
        for index, car in enumerate(contract["cars"])
    }


class V225RaceGridAdapterTests(unittest.TestCase):
    def test_builds_exact_official_18_car_grid_for_v91(self):
        cars = build_v91_race_grid_v225(explicit_test_inputs())
        self.assertEqual(len(cars), 18)
        self.assertEqual(len({car.car_id for car in cars}), 18)
        self.assertEqual({car.profile.team for car in cars}, set(OFFICIAL_TEAMS))
        self.assertTrue(all(car.starting_compound == "Medium" for car in cars))

    def test_rejects_missing_or_extra_driver_inputs(self):
        inputs = explicit_test_inputs()
        inputs.pop(next(iter(inputs)))
        with self.assertRaisesRegex(ValueError, "official 18 drivers exactly"):
            build_v91_race_grid_v225(inputs)
        inputs = explicit_test_inputs()
        inputs["UNKNOWN DRIVER"] = {
            "base_lap_time_s": 90.0,
            "initial_fuel_kg": 30.0,
            "starting_compound": "Medium",
        }
        with self.assertRaisesRegex(ValueError, "official 18 drivers exactly"):
            build_v91_race_grid_v225(inputs)

    def test_rejects_missing_race_specific_values(self):
        inputs = explicit_test_inputs()
        first = next(iter(inputs))
        del inputs[first]["initial_fuel_kg"]
        with self.assertRaisesRegex(ValueError, "missing=.*initial_fuel_kg"):
            build_v91_race_grid_v225(inputs)

    def test_rejects_invalid_race_specific_values(self):
        inputs = explicit_test_inputs()
        first = next(iter(inputs))
        inputs[first]["base_lap_time_s"] = 0
        with self.assertRaisesRegex(ValueError, "base lap time"):
            build_v91_race_grid_v225(inputs)
        inputs = explicit_test_inputs()
        first = next(iter(inputs))
        inputs[first]["starting_compound"] = "Intermediate"
        with self.assertRaisesRegex(ValueError, "starting compound"):
            build_v91_race_grid_v225(inputs)

    def test_keeps_v91_defaults_for_crew_and_pace_variation(self):
        cars = build_v91_race_grid_v225(explicit_test_inputs())
        self.assertTrue(all(car.crew_skill == 70 for car in cars))
        self.assertTrue(all(car.pace_variation_s == 0.0 for car in cars))


if __name__ == "__main__":
    unittest.main(verbosity=2)
