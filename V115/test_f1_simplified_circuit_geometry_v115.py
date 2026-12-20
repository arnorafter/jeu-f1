import unittest
from f1_simplified_circuit_geometry_v115 import load_simplified_circuit_geometry_v115


class V115SimplifiedCircuitGeometryTests(unittest.TestCase):
    def test_loads_all_18_geometry_only_profiles(self):
        circuits = load_simplified_circuit_geometry_v115()
        self.assertEqual(len(circuits), 18)
        self.assertEqual(circuits[0]["gp"], "Abu Dhabi")
        self.assertEqual(circuits[10]["gp"], "Hockenheim")
        self.assertEqual(circuits[11]["gp"], "Nürburgring")
        self.assertTrue(all(x["profile_status"] == "simplified_geometry_only" for x in circuits))

    def test_all_segment_shares_sum_to_one_hundred_percent(self):
        for circuit in load_simplified_circuit_geometry_v115():
            total = sum(circuit[k] for k in ("straight_pct", "fast_corner_pct", "medium_corner_pct", "slow_corner_pct"))
            self.assertAlmostEqual(total, 100.0, delta=0.15)


if __name__ == "__main__":
    unittest.main()
