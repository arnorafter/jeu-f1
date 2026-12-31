import math
import unittest
from pathlib import Path

from V375.track_geometry_v375 import (
    TrackGeometryV375, TurnDirectionV375, audit_circuit_coverage_v375,
)


def circle(radius=20.0, count=120, ccw=True):
    sign = 1 if ccw else -1
    return [(radius * math.cos(sign * 2 * math.pi * i / count),
             radius * math.sin(sign * 2 * math.pi * i / count))
            for i in range(count)]


class TrackGeometryTestsV375(unittest.TestCase):
    def test_right_positive_projection_on_ccw_circle(self):
        track = TrackGeometryV375.from_points("test", circle())
        p = track.project_xy(22.0, 0.0)
        self.assertAlmostEqual(p.lateral_offset_m, 2.0, delta=0.12)
        self.assertAlmostEqual(p.projection_error_m, 2.0, delta=0.12)

    def test_left_offset_is_negative(self):
        track = TrackGeometryV375.from_points("test", circle())
        p = track.project_xy(18.0, 0.0)
        self.assertAlmostEqual(p.lateral_offset_m, -2.0, delta=0.12)

    def test_ccw_curve_is_left_and_clockwise_is_right(self):
        left = TrackGeometryV375.from_points("ccw", circle())
        right = TrackGeometryV375.from_points("cw", circle(ccw=False))
        self.assertEqual(left.turn_direction_at(0.0, lookahead_m=8.0),
                         TurnDirectionV375.LEFT)
        self.assertEqual(right.turn_direction_at(0.0, lookahead_m=8.0),
                         TurnDirectionV375.RIGHT)

    def test_straight_segment_classifies_straight(self):
        track = TrackGeometryV375.from_points(
            "rounded rectangle", [(0, 0), (40, 0), (40, 20), (0, 20)]
        )
        self.assertEqual(track.turn_direction_at(10.0, lookahead_m=2.0),
                         TurnDirectionV375.STRAIGHT)

    def test_distance_wraps_at_finish_line(self):
        track = TrackGeometryV375.from_points("test", circle())
        p = track.project_xy(20.0, 0.0)
        self.assertGreaterEqual(p.circuit_distance_m, 0.0)
        self.assertLess(p.circuit_distance_m, track.circuit_length_m)

    def test_rejects_nonfinite_and_zero_segments(self):
        with self.assertRaises(ValueError):
            TrackGeometryV375.from_points("bad", [(0, 0), (1, 0), (float("nan"), 2)])
        with self.assertRaises(ValueError):
            TrackGeometryV375.from_points("bad", [(0, 0), (1, 0), (1, 0), (0, 1)])

    def test_v141_catalogue_loads_all_12_attributed_centerlines(self):
        path = Path(__file__).resolve().parents[1] / 'V141' / 'tumftm_track_centerlines_v141.json'
        from V375.track_geometry_v375 import load_tumftm_centerlines_v375
        tracks = load_tumftm_centerlines_v375(path)
        self.assertEqual(len(tracks), 12)
        self.assertIn('Monza', tracks)
        self.assertTrue(all(track.circuit_length_m > 0 for track in tracks.values()))

    def test_exact_name_coverage_audit_does_not_invent_aliases(self):
        result = audit_circuit_coverage_v375(
            ["A", "B", "C"], ["A", "C", "external-only"]
        )
        self.assertEqual(result["exact_name_matches"], ["A", "C"])
        self.assertEqual(result["missing_or_alias_review_required"], ["B"])


if __name__ == "__main__":
    unittest.main()
