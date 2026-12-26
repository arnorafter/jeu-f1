from __future__ import annotations

import unittest

from V203.audit_raw_pairwise_gps_distance_v203 import pairwise_distance_m


class RawPairwiseDistanceTests(unittest.TestCase):
    def test_scale_and_euclidean_distance(self) -> None:
        result = pairwise_distance_m(0, 0, 30, 40)
        self.assertAlmostEqual(result["distance_m"], 5.0, places=6)
        self.assertEqual(result["dx_raw_units"], -30.0)
        self.assertEqual(result["dy_raw_units"], -40.0)

    def test_identical_coordinates_have_zero_distance(self) -> None:
        result = pairwise_distance_m(125, -80, 125, -80)
        self.assertEqual(result["distance_m"], 0.0)

    def test_distance_is_symmetric(self) -> None:
        a = pairwise_distance_m(10, 20, 40, 60)
        b = pairwise_distance_m(40, 60, 10, 20)
        self.assertAlmostEqual(a["distance_m"], b["distance_m"], places=12)

    def test_rejects_non_finite_coordinates(self) -> None:
        with self.assertRaises(ValueError):
            pairwise_distance_m(0, 0, float("nan"), 1)

    def test_diagonal_distance(self) -> None:
        result = pairwise_distance_m(0, 0, 10, 10)
        self.assertAlmostEqual(result["distance_m"], 1.41421356237, places=8)


if __name__ == "__main__":
    unittest.main()
