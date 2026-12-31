"""Tests for explicit car-envelope overlap detection."""
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V378.car_envelope_overlap_v378 import (
    CarEnvelopeV378, detect_potential_overlaps_v378,
)


class V378Tests(unittest.TestCase):
    def make_run(self, lateral_b=0.0, longitudinal_b=101.0):
        rows = {}
        for i in range(18):
            cid = f"C{i:02d}"
            distance = 100.0 if i == 0 else (longitudinal_b if i == 1 else 500.0 + i * 100)
            offset = 0.0 if i != 1 else lateral_b
            rows[cid] = (LateralMotionSampleV377(0.0, distance, 180.0, offset),)
        return LateralMotionRunV377(5000.0, rows)

    def envelopes(self):
        return {f"C{i:02d}": CarEnvelopeV378(f"C{i:02d}", 5.0, 2.0)
                for i in range(18)}

    def test_detects_overlap_when_both_axes_intersect(self):
        result = detect_potential_overlaps_v378(self.make_run(), self.envelopes())
        self.assertEqual(len(result), 1)
        self.assertEqual((result[0].car_a, result[0].car_b), ("C00", "C01"))

    def test_no_overlap_when_lateral_envelopes_are_separate(self):
        result = detect_potential_overlaps_v378(
            self.make_run(lateral_b=2.1, longitudinal_b=101.0), self.envelopes()
        )
        self.assertEqual(result, ())

    def test_no_overlap_when_longitudinal_envelopes_are_separate(self):
        result = detect_potential_overlaps_v378(
            self.make_run(lateral_b=0.0, longitudinal_b=110.0), self.envelopes()
        )
        self.assertEqual(result, ())

    def test_circular_distance_across_start_finish(self):
        run = self.make_run(longitudinal_b=4998.0)
        # C00 at 100m and C01 at 4998m are 102m apart on a 5000m lap.
        self.assertEqual(detect_potential_overlaps_v378(run, self.envelopes()), ())

    def test_requires_explicit_envelope_for_all_cars(self):
        env = self.envelopes()
        del env["C17"]
        with self.assertRaises(ValueError):
            detect_potential_overlaps_v378(self.make_run(), env)

    def test_rejects_non_positive_dimensions(self):
        env = self.envelopes()
        env["C00"] = CarEnvelopeV378("C00", 0.0, 2.0)
        with self.assertRaises(ValueError):
            detect_potential_overlaps_v378(self.make_run(), env)


if __name__ == "__main__":
    unittest.main()
