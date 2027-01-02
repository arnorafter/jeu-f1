"""V404 adaptive continuous oriented-rectangle clearance tests."""
import unittest
from types import SimpleNamespace
from V404.swept_rectangles_v404 import audit_swept_rectangles_v404


def make(a, b, heading_a=(1, 0), heading_b=(1, 0), overlaps=()):
    times = tuple(float(i) for i in range(len(a)))
    def poses(points, heading):
        return tuple(SimpleNamespace(timestamp_s=t, x_m=p[0], y_m=p[1],
                                     heading_x=heading[0], heading_y=heading[1])
                     for t, p in zip(times, points))
    sampled = SimpleNamespace(attacker_id="A", defender_id="B",
        world_poses_by_car={"A": poses(a, heading_a), "B": poses(b, heading_b)},
        overlap_count=len(overlaps))
    return audit_swept_rectangles_v404(sampled,
        vehicle_length_m_by_car={"A":4.5,"B":4.5},
        vehicle_width_m_by_car={"A":2.0,"B":2.0}, max_subdivisions=64)


class V404Tests(unittest.TestCase):
    def test_parallel_side_by_side_with_gap_is_certified(self):
        result = make(((0,0),(10,0)), ((0,3.2),(10,3.2)))
        self.assertEqual(result.certified_clear_interval_count, 1)
        self.assertGreater(result.intervals[0].minimum_midpoint_sat_gap_m,
                           result.intervals[0].motion_bound_m)

    def test_exact_rectangle_tangency_is_reported_as_contact(self):
        # Two 2m-wide cars with centres exactly 2m apart are touching.
        result = make(((0,0),(10,0)), ((0,2.0),(10,2.0)))
        self.assertEqual(result.unresolved_interval_count, 1)
        self.assertTrue(result.intervals[0].midpoint_overlap_detected)
        self.assertFalse(result.intervals[0].certified_clear)

    def test_crossing_between_samples_is_not_certified(self):
        result = make(((0,0),(10,0)), ((10,0),(0,0)))
        self.assertEqual(result.unresolved_interval_count, 1)
        self.assertFalse(result.intervals[0].certified_clear)
        self.assertTrue(result.intervals[0].midpoint_overlap_detected)

    def test_rotating_nearby_rectangles_remain_conservative(self):
        result = make(((0,0),(0,0)), ((0,3.0),(0,3.0)),
                      heading_a=(1,0), heading_b=(0,1))
        self.assertEqual(result.unresolved_interval_count, 1)

    def test_invalid_subdivision_count_rejected(self):
        sampled = SimpleNamespace(attacker_id="A", defender_id="B",
            world_poses_by_car={
                "A": (SimpleNamespace(timestamp_s=0,x_m=0,y_m=0,heading_x=1,heading_y=0),
                      SimpleNamespace(timestamp_s=1,x_m=1,y_m=0,heading_x=1,heading_y=0)),
                "B": (SimpleNamespace(timestamp_s=0,x_m=0,y_m=10,heading_x=1,heading_y=0),
                      SimpleNamespace(timestamp_s=1,x_m=1,y_m=10,heading_x=1,heading_y=0))},
            overlap_count=0)
        with self.assertRaises(ValueError):
            audit_swept_rectangles_v404(sampled,
                vehicle_length_m_by_car={"A":4.5,"B":4.5},
                vehicle_width_m_by_car={"A":2.0,"B":2.0}, max_subdivisions=0)



if __name__ == "__main__":
    unittest.main(verbosity=2)
