"""V402 conservative swept world-plane duel tests."""
import unittest
from types import SimpleNamespace

from V402.swept_world_duel_v402 import (
    _segment_distance_to_origin_v402,
    audit_swept_world_duel_v402,
)


def audit(points_a, points_b, overlaps=()):
    times = tuple(float(i) for i in range(len(points_a)))
    a = tuple(SimpleNamespace(timestamp_s=t, x_m=x, y_m=y) for t, (x, y) in zip(times, points_a))
    b = tuple(SimpleNamespace(timestamp_s=t, x_m=x, y_m=y) for t, (x, y) in zip(times, points_b))
    frames = tuple(SimpleNamespace(rectangles_overlap=i in overlaps) for i in range(len(times)))
    sampled = SimpleNamespace(
        attacker_id="A", defender_id="B",
        world_poses_by_car={"A": a, "B": b},
        frames=frames, overlap_count=len(overlaps),
    )
    dims = {"A": 4.5, "B": 4.5}
    widths = {"A": 2.0, "B": 2.0}
    return audit_swept_world_duel_v402(
        sampled, vehicle_length_m_by_car=dims, vehicle_width_m_by_car=widths
    )


class V402SweptWorldTests(unittest.TestCase):
    def test_segment_distance_detects_mid_interval_crossing(self):
        self.assertAlmostEqual(_segment_distance_to_origin_v402(8, 0, -8, 0), 0.0)
        self.assertAlmostEqual(_segment_distance_to_origin_v402(8, 8, 12, 8), (128.0 ** 0.5))

    def test_distant_relative_segment_is_certified_clear(self):
        result = audit(((0, 0), (10, 0)), ((0, 20), (10, 20)))
        self.assertEqual(result.certified_clear_interval_count, 1)
        self.assertEqual(result.unresolved_interval_count, 0)
        self.assertTrue(result.intervals[0].certified_clear)

    def test_mid_interval_crossing_is_unresolved_even_if_endpoints_are_separate(self):
        result = audit(((0, 0), (10, 0)), ((10, 0), (0, 0)))
        self.assertEqual(result.certified_clear_interval_count, 0)
        self.assertEqual(result.unresolved_interval_count, 1)
        self.assertFalse(result.intervals[0].certified_clear)
        self.assertEqual(result.sampled_overlap_count, 0)

    def test_unresolved_is_not_mislabeled_as_collision(self):
        result = audit(((0, 0), (10, 0)), ((10, 0), (0, 0)))
        self.assertEqual(result.sampled_overlap_count, 0)
        self.assertEqual(result.intervals[0].sampled_overlap_at_start, False)
        self.assertEqual(result.intervals[0].sampled_overlap_at_end, False)

    def test_invalid_dimensions_are_rejected(self):
        sampled = SimpleNamespace(
            attacker_id="A", defender_id="B",
            world_poses_by_car={
                "A": (SimpleNamespace(timestamp_s=0, x_m=0, y_m=0), SimpleNamespace(timestamp_s=1, x_m=1, y_m=0)),
                "B": (SimpleNamespace(timestamp_s=0, x_m=0, y_m=10), SimpleNamespace(timestamp_s=1, x_m=1, y_m=10)),
            }, frames=(SimpleNamespace(rectangles_overlap=False), SimpleNamespace(rectangles_overlap=False)),
            overlap_count=0,
        )
        with self.assertRaises(ValueError):
            audit_swept_world_duel_v402(sampled, vehicle_length_m_by_car={"A": 0, "B": 4}, vehicle_width_m_by_car={"A": 2, "B": 2})


if __name__ == "__main__":
    unittest.main(verbosity=2)
