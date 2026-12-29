import unittest
from V318.exclusive_distance_allocation_v318 import allocate_exclusive_distance


class ExclusiveDistanceAllocationTests(unittest.TestCase):
    def test_priority_braking_then_corner_then_acceleration(self):
        result = allocate_exclusive_distance([
            {"feature": "acceleration_out", "start_m": 0, "end_m": 100},
            {"feature": "fast_corner", "start_m": 20, "end_m": 80},
            {"feature": "braking_strong", "start_m": 40, "end_m": 60},
        ])
        totals = result["distance_by_feature_m"]
        self.assertEqual(totals["acceleration_out"], 40)
        self.assertEqual(totals["fast_corner"], 40)
        self.assertEqual(totals["braking_strong"], 20)
        self.assertEqual(result["union_distance_m"], 100)
        self.assertEqual(result["allocated_distance_m"], 100)

    def test_overlapping_braking_subtypes_do_not_double_count(self):
        result = allocate_exclusive_distance([
            {"feature": "braking_strong", "start_m": 0, "end_m": 50},
            {"feature": "braking_medium", "start_m": 25, "end_m": 75},
        ])
        totals = result["distance_by_feature_m"]
        self.assertEqual(totals["braking_strong"], 50)
        self.assertEqual(totals["braking_medium"], 25)
        self.assertEqual(result["allocated_distance_m"], 75)

    def test_gaps_are_not_filled(self):
        result = allocate_exclusive_distance([
            {"feature": "slow_corner", "start_m": 10, "end_m": 20},
            {"feature": "relaunch", "start_m": 30, "end_m": 40},
        ])
        self.assertEqual(result["union_distance_m"], 20)
        self.assertEqual(len(result["segments"]), 2)

    def test_invalid_feature_or_bounds_rejected(self):
        with self.assertRaises(ValueError):
            allocate_exclusive_distance([{"feature": "unknown", "start_m": 0, "end_m": 1}])
        with self.assertRaises(ValueError):
            allocate_exclusive_distance([{"feature": "fast_corner", "start_m": 2, "end_m": 1}])


if __name__ == "__main__":
    unittest.main()
