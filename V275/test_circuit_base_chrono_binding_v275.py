import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
from f1_integrated_race_engine_v91 import RaceCarV91
from V120.f1_car_potential_generator_v120 import calculate_team_gp_car_potential_v120
from V132.f1_detailed_portion_chrono_v132 import build_detailed_base_chrono_matrix_v132
from V275.circuit_base_chrono_binding_v275 import bind_circuit_base_chrono_to_cars_v275, build_circuit_base_chrono_by_gp_v275


def official_grid_v275():
    return tuple(RaceCarV91(f"CAR-{index:02d}", profile, 90.0, 110.0, "Medium", crew_skill=70, pace_variation_s=0.0)
                 for index, profile in enumerate(load_driver_profiles_v116(), 1))


class CircuitBaseChronoBindingV275Tests(unittest.TestCase):
    def test_exact_18_circuit_neutral_chronos_match_v132(self):
        actual = build_circuit_base_chrono_by_gp_v275()
        expected = {row["gp"]: row["base_chrono_s"] for row in build_detailed_base_chrono_matrix_v132()}
        self.assertEqual(tuple(actual), OFFICIAL_GPS)
        self.assertEqual(set(actual), set(OFFICIAL_GPS))
        for gp in OFFICIAL_GPS:
            self.assertAlmostEqual(actual[gp], expected[gp], places=10)

    def test_each_of_18_grids_gets_its_own_neutral_chrono(self):
        grid, chronos = official_grid_v275(), build_circuit_base_chrono_by_gp_v275()
        for gp in OFFICIAL_GPS:
            prepared = bind_circuit_base_chrono_to_cars_v275(grid, gp, chronos[gp])
            self.assertEqual(len(prepared), 18)
            self.assertTrue(all(car.base_lap_time_s == chronos[gp] for car in prepared))
            self.assertEqual([car.car_id for car in prepared], [car.car_id for car in grid])

    def test_v92_applies_frozen_vehicle_gain_once_after_neutral_chrono(self):
        from V92.f1_vehicle_potential_v92 import prepare_grid_v92
        grid, chronos = official_grid_v275(), build_circuit_base_chrono_by_gp_v275()
        for gp in OFFICIAL_GPS:
            prepared = prepare_grid_v92(bind_circuit_base_chrono_to_cars_v275(grid, gp, chronos[gp]), gp)
            for car in prepared.cars:
                gain = calculate_team_gp_car_potential_v120(car.profile.team, gp)["car_gain_s_per_lap"]
                self.assertAlmostEqual(car.base_lap_time_s, chronos[gp] - gain, places=9)
        self.assertNotEqual(chronos["Hockenheim"], chronos["Nürburgring"])

    def test_rejects_incomplete_grid_unknown_gp_and_invalid_chrono(self):
        grid = official_grid_v275()
        with self.assertRaisesRegex(ValueError, "18 uniquely"):
            bind_circuit_base_chrono_to_cars_v275(grid[:-1], "Monza", 90.0)
        with self.assertRaisesRegex(ValueError, "unknown Grand Prix"):
            bind_circuit_base_chrono_to_cars_v275(grid, "Monaco", 90.0)
        with self.assertRaisesRegex(ValueError, "positive finite"):
            bind_circuit_base_chrono_to_cars_v275(grid, "Monza", float("nan"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
