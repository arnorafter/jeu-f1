import unittest

from V91.f1_integrated_race_engine_v91 import calculate_circuit_affinity_delta_for_lap_v91


class CircuitAffinityDistanceV91Tests(unittest.TestCase):
    def test_reference_delta_is_accumulated_over_complete_distance(self):
        self.assertAlmostEqual(calculate_circuit_affinity_delta_for_lap_v91(0.30 / 3000, 3000), 0.30)
        self.assertAlmostEqual(calculate_circuit_affinity_delta_for_lap_v91(-0.30 / 6000, 6000), -0.30)
        self.assertAlmostEqual(calculate_circuit_affinity_delta_for_lap_v91(0.15 / 5000, 5000), 0.15)

    def test_formation_lap_has_no_affinity_effect(self):
        self.assertEqual(calculate_circuit_affinity_delta_for_lap_v91(0.30 / 3000, 3000, formation_lap=True), 0.0)

    def test_rejects_invalid_rate_or_distance(self):
        with self.assertRaises(ValueError):
            calculate_circuit_affinity_delta_for_lap_v91(float("nan"), 3000)
        with self.assertRaises(ValueError):
            calculate_circuit_affinity_delta_for_lap_v91(0.0001, 0)


if __name__ == "__main__":
    unittest.main()
