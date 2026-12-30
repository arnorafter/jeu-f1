import unittest
from dataclasses import dataclass
from types import SimpleNamespace

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V316.pilot_circuit_affinity_v316 import (
    BARÈME, calculate_affinity_delta_v316, load_affinity_matrix_v316,
    apply_circuit_affinity_to_grid_v316, circuit_lap_length_m_v316,
)
from V91.f1_integrated_race_engine_v91 import calculate_circuit_affinity_delta_for_lap_v91


@dataclass(frozen=True)
class Car:
    profile: object
    base_lap_time_s: float
    circuit_affinity_delta_s_per_meter: float = 0.0
    circuit_affinity_lap_length_m: float | None = None


class PilotCircuitAffinityV316Tests(unittest.TestCase):
    def test_complete_324_pair_matrix_and_distribution(self):
        matrix = load_affinity_matrix_v316()
        self.assertEqual(len(matrix), 18)
        self.assertEqual(sum(map(len, matrix.values())), 324)
        for driver, circuits in matrix.items():
            self.assertEqual(set(circuits), set(OFFICIAL_GPS), driver)
            self.assertEqual({code: list(circuits.values()).count(code) for code in BARÈME}, {-2: 3, -1: 3, 0: 6, 1: 3, 2: 3})
            for gp, code in circuits.items():
                self.assertEqual(calculate_affinity_delta_v316(driver, gp, matrix=matrix), BARÈME[code])

    def test_exact_signed_scale(self):
        self.assertEqual(BARÈME, {-2: 0.30, -1: 0.15, 0: 0.0, 1: -0.15, 2: -0.30})

    def test_attaches_distance_rate_to_all_18_cars_without_mutation(self):
        matrix = load_affinity_matrix_v316()
        cars = [Car(SimpleNamespace(driver=d), 90.0) for d in matrix]
        adjusted, report = apply_circuit_affinity_to_grid_v316(cars, "Mexico", matrix=matrix)
        self.assertEqual(len(adjusted), 18)
        self.assertTrue(report["applied_once_as_distance_rate"])
        length = circuit_lap_length_m_v316("Mexico")
        self.assertAlmostEqual(report["circuit_lap_length_m"], length)
        for car in adjusted:
            delta = BARÈME[matrix[car.profile.driver]["Mexico"]]
            self.assertAlmostEqual(car.base_lap_time_s, 90.0)
            self.assertAlmostEqual(car.circuit_affinity_delta_s_per_meter, delta / length)
            self.assertAlmostEqual(car.circuit_affinity_delta_s_per_meter * length, delta)
        self.assertTrue(all(car.base_lap_time_s == 90.0 for car in cars))

    def test_distance_normalization_preserves_reference_delta(self):
        self.assertAlmostEqual(0.30 / 3000, 0.0001)
        self.assertAlmostEqual(0.30 / 6000, 0.00005)
        self.assertAlmostEqual(calculate_circuit_affinity_delta_for_lap_v91(0.30 / 3000, 3000), 0.30)
        self.assertAlmostEqual(calculate_circuit_affinity_delta_for_lap_v91(-0.30 / 6000, 6000), -0.30)
        self.assertEqual(calculate_circuit_affinity_delta_for_lap_v91(0.30 / 3000, 3000, formation_lap=True), 0.0)

    def test_rejects_unknown_gp(self):
        with self.assertRaises(ValueError):
            calculate_affinity_delta_v316("Alain Prost", "Monaco")


if __name__ == "__main__":
    unittest.main()
