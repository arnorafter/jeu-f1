import unittest

from V91.f1_integrated_race_engine_v91 import calculate_circuit_affinity_third_gains_v91


class CircuitAffinityThirdsV91Tests(unittest.TestCase):
    def test_all_five_validated_gains_are_split_equally(self):
        cases = ((0.30, 0.10), (0.15, 0.05), (0.0, 0.0), (-0.15, -0.05), (-0.30, -0.10))
        for lap_gain, expected_third in cases:
            with self.subTest(lap_gain=lap_gain):
                thirds = calculate_circuit_affinity_third_gains_v91(lap_gain)
                for actual in thirds:
                    self.assertAlmostEqual(actual, expected_third)
                self.assertAlmostEqual(sum(thirds), lap_gain)

    def test_formation_lap_has_no_affinity_gain(self):
        self.assertEqual(calculate_circuit_affinity_third_gains_v91(0.30, formation_lap=True), (0.0, 0.0, 0.0))

    def test_rejects_invalid_gain(self):
        for invalid in (float("nan"), float("inf"), True):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                calculate_circuit_affinity_third_gains_v91(invalid)


if __name__ == "__main__":
    unittest.main()
