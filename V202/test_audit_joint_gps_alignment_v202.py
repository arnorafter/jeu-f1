from __future__ import annotations

import unittest

import numpy as np

from V202.audit_joint_gps_alignment_v202 import project_lap_points


class JointProjectionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.centerline = np.asarray([
            [0.0, 0.0], [10.0, 0.0], [10.0, 10.0], [0.0, 10.0]
        ])

    def test_forward_lap_reports_positive_left_offset(self) -> None:
        points = np.asarray([[2.0, 1.5], [4.0, 1.5], [6.0, 1.5]])
        result = project_lap_points(points, self.centerline)
        self.assertEqual(result["direction"], "FORWARD")
        self.assertTrue(np.allclose(result["lateral_m"], [1.5, 1.5, 1.5]))

    def test_reverse_lap_uses_direction_relative_left_offset(self) -> None:
        points = np.asarray([[6.0, 1.5], [4.0, 1.5], [2.0, 1.5]])
        result = project_lap_points(points, self.centerline)
        self.assertEqual(result["direction"], "REVERSE")
        self.assertTrue(np.allclose(result["lateral_m"], [-1.5, -1.5, -1.5]))

    def test_longitudinal_progress_is_monotonic_for_forward_samples(self) -> None:
        points = np.asarray([[2.0, 1.0], [4.0, 1.0], [6.0, 1.0]])
        result = project_lap_points(points, self.centerline)
        self.assertEqual(result["direction"], "FORWARD")
        self.assertTrue(np.all(np.diff(result["progress_m"]) > 0))

    def test_rejects_non_finite_points(self) -> None:
        with self.assertRaises(ValueError):
            project_lap_points(np.asarray([[1.0, 1.0], [float("nan"), 2.0]]), self.centerline)

    def test_rejects_too_few_points(self) -> None:
        with self.assertRaises(ValueError):
            project_lap_points(np.asarray([[1.0, 1.0]]), self.centerline)


if __name__ == "__main__":
    unittest.main()
