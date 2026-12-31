import math
import unittest

from V375.track_geometry_v375 import TrackGeometryV375
from V375.lateral_path_v375 import (
    LateralControlPointV375, LateralPathProfileV375,
    position_from_distance_offset_v375, position_from_profile_v375,
    width_status_v375,
)


def circle(radius=20.0, count=240):
    return [(radius * math.cos(2 * math.pi * i / count),
             radius * math.sin(2 * math.pi * i / count))
            for i in range(count)]


class LateralPathTestsV375(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.track = TrackGeometryV375.from_points("test", circle())

    def test_right_positive_offset_generates_xy_and_projects_back(self):
        pos = position_from_distance_offset_v375(self.track, 0.0, 2.0)
        projected = self.track.project_xy(pos.x_m, pos.y_m)
        self.assertAlmostEqual(projected.lateral_offset_m, 2.0, delta=0.12)
        self.assertAlmostEqual(projected.circuit_distance_m, 0.0,
                               delta=0.12)
        self.assertAlmostEqual(pos.x_m, 22.0, delta=0.12)

    def test_left_offset_is_negative_and_generates_opposite_side(self):
        pos = position_from_distance_offset_v375(self.track, 0.0, -2.0)
        projected = self.track.project_xy(pos.x_m, pos.y_m)
        self.assertAlmostEqual(projected.lateral_offset_m, -2.0, delta=0.12)
        self.assertAlmostEqual(pos.x_m, 18.0, delta=0.12)

    def test_profile_interpolates_and_wraps_over_finish_line(self):
        profile = LateralPathProfileV375.from_controls([
            LateralControlPointV375(10.0, -2.0),
            LateralControlPointV375(30.0, 2.0),
        ], self.track.circuit_length_m)
        self.assertAlmostEqual(profile.offset_at(20.0), 0.0)
        # Across the finish line, interpolation runs from the last point to first.
        length = self.track.circuit_length_m
        expected = 2.0 + ((length - 30.0) / (length - 20.0)) * -4.0
        self.assertAlmostEqual(profile.offset_at(0.0), expected, delta=1e-8)

    def test_profile_position_uses_runtime_offset(self):
        profile = LateralPathProfileV375.from_controls([
            LateralControlPointV375(0.0, 1.5),
        ], self.track.circuit_length_m)
        pos = position_from_profile_v375(self.track, profile, 15.0)
        self.assertAlmostEqual(pos.lateral_offset_m, 1.5)

    def test_width_status_is_unknown_when_source_widths_missing(self):
        pos = position_from_distance_offset_v375(self.track, 0.0, 50.0)
        self.assertEqual(width_status_v375(None, pos), "UNKNOWN_NO_SOURCE_WIDTHS")

    def test_width_status_uses_aligned_source_profile(self):
        pos = position_from_distance_offset_v375(self.track, 0.0, 2.0)
        widths = tuple((3.0, 3.0) for _ in self.track.points_xy_m)
        self.assertEqual(width_status_v375(widths, pos),
                         "WITHIN_SOURCE_WIDTH_PROFILE")
        outside = position_from_distance_offset_v375(self.track, 0.0, 4.0)
        self.assertEqual(width_status_v375(widths, outside),
                         "OUTSIDE_SOURCE_WIDTH_PROFILE")

    def test_rejects_bad_profile_inputs(self):
        with self.assertRaises(ValueError):
            LateralPathProfileV375.from_controls([], self.track.circuit_length_m)
        with self.assertRaises(ValueError):
            LateralPathProfileV375.from_controls([
                LateralControlPointV375(2.0, 0.0),
                LateralControlPointV375(1.0, 1.0),
            ], self.track.circuit_length_m)
        with self.assertRaises(ValueError):
            position_from_distance_offset_v375(self.track, 0.0, float("nan"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
