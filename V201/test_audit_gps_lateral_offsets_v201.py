from __future__ import annotations

import unittest

import numpy as np

from V201.audit_gps_lateral_offsets_v201 import signed_lateral_offsets


class SignedLateralOffsetTests(unittest.TestCase):
    def setUp(self) -> None:
        # Closed rectangular centerline, in counter-clockwise order.
        self.centerline = np.asarray([
            [0.0, 0.0], [10.0, 0.0], [10.0, 10.0], [0.0, 10.0]
        ])

    def test_left_of_forward_segment_is_positive(self) -> None:
        offsets = signed_lateral_offsets(
            np.asarray([[5.0, 2.0]]), self.centerline, "FORWARD"
        )
        self.assertAlmostEqual(float(offsets[0]), 2.0, places=6)

    def test_right_of_forward_segment_is_negative(self) -> None:
        offsets = signed_lateral_offsets(
            np.asarray([[5.0, -3.0]]), self.centerline, "FORWARD"
        )
        self.assertAlmostEqual(float(offsets[0]), -3.0, places=6)

    def test_reverse_direction_flips_left_right_convention(self) -> None:
        offsets = signed_lateral_offsets(
            np.asarray([[5.0, 2.0]]), self.centerline, "REVERSE"
        )
        self.assertAlmostEqual(float(offsets[0]), -2.0, places=6)

    def test_rejects_unknown_direction(self) -> None:
        with self.assertRaises(ValueError):
            signed_lateral_offsets(
                np.asarray([[5.0, 2.0]]), self.centerline, "SIDEWAYS"
            )

    def test_rejects_non_finite_coordinates(self) -> None:
        with self.assertRaises(ValueError):
            signed_lateral_offsets(
                np.asarray([[float("nan"), 2.0]]), self.centerline, "FORWARD"
            )


if __name__ == "__main__":
    unittest.main()
