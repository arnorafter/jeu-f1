import unittest
from dataclasses import dataclass
from types import SimpleNamespace
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V316.pilot_circuit_affinity_v316 import BARÈME, calculate_affinity_delta_v316, load_affinity_matrix_v316, apply_circuit_affinity_to_grid_v316

@dataclass(frozen=True)
class Car:
    profile: object
    base_lap_time_s: float

class PilotCircuitAffinityV316Tests(unittest.TestCase):
    def test_complete_324_pair_matrix_and_distribution(self):
        matrix = load_affinity_matrix_v316()
        self.assertEqual(len(matrix), 18)
        self.assertEqual(sum(map(len, matrix.values())), 324)
        for driver, circuits in matrix.items():
            self.assertEqual(set(circuits), set(OFFICIAL_GPS), driver)
            self.assertEqual({code: list(circuits.values()).count(code) for code in BARÈME}, {-2:3,-1:3,0:6,1:3,2:3})
            for gp, code in circuits.items():
                self.assertEqual(calculate_affinity_delta_v316(driver, gp, matrix=matrix), BARÈME[code])

    def test_exact_signed_scale(self):
        self.assertEqual(BARÈME, {-2:0.30,-1:0.15,0:0.0,1:-0.15,2:-0.30})

    def test_applies_once_to_all_18_cars_without_mutation(self):
        matrix=load_affinity_matrix_v316()
        cars=[Car(SimpleNamespace(driver=d),90.0) for d in matrix]
        adjusted, report=apply_circuit_affinity_to_grid_v316(cars,"Mexico",matrix=matrix)
        self.assertEqual(len(adjusted),18)
        self.assertTrue(report["applied_once_to_base_lap_time"])
        for car in adjusted:
            delta=BARÈME[matrix[car.profile.driver]["Mexico"]]
            self.assertAlmostEqual(car.base_lap_time_s,90.0+delta)
        self.assertTrue(all(car.base_lap_time_s==90.0 for car in cars))

    def test_rejects_unknown_gp(self):
        with self.assertRaises(ValueError):
            calculate_affinity_delta_v316("Alain Prost","Monaco")

if __name__ == "__main__":
    unittest.main()
