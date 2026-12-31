"""Tests for the explicit V378 Frenet envelope overlap screen."""
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V378.vehicle_envelope_overlap_v378 import audit_vehicle_envelope_overlaps_v378


def make_run():
    samples = {}
    for i in range(18):
        cid = f"C{i:02d}"
        # C00 and C01 share the same longitudinal station; others are separated.
        distance = 100.0 if i < 2 else 300.0 + i * 100.0
        lateral = 0.0 if i == 0 else (0.2 if i == 1 else 10.0 + i)
        samples[cid] = (
            LateralMotionSampleV377(0.0, distance, 100.0, lateral),
            LateralMotionSampleV377(0.5, distance + 2.0, 100.0, lateral),
        )
    return LateralMotionRunV377(10000.0, samples)


class V378Tests(unittest.TestCase):
    def dimensions(self):
        ids = {f"C{i:02d}" for i in range(18)}
        return ({cid: 4.0 for cid in ids}, {cid: 2.0 for cid in ids})

    def test_detects_explicit_rectangle_overlap(self):
        lengths, widths = self.dimensions()
        result = audit_vehicle_envelope_overlaps_v378(
            make_run(), vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths
        )
        self.assertEqual(result.checked_timestamps, 2)
        self.assertEqual(result.checked_pairs_per_timestamp, 153)
        self.assertEqual(len(result.overlaps), 2)
        self.assertEqual((result.overlaps[0].car_a, result.overlaps[0].car_b), ("C00", "C01"))

    def test_no_overlap_when_lateral_clearance_is_sufficient(self):
        run = make_run()
        rows = dict(run.samples_by_car)
        rows["C01"] = tuple(
            LateralMotionSampleV377(x.timestamp_s, x.distance_m, x.speed_kmh, 3.0)
            for x in rows["C01"]
        )
        lengths, widths = self.dimensions()
        result = audit_vehicle_envelope_overlaps_v378(
            LateralMotionRunV377(run.circuit_length_m, rows),
            vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths
        )
        self.assertEqual(result.overlaps, ())

    def test_requires_dimensions_for_all_cars(self):
        lengths, widths = self.dimensions()
        lengths.pop("C17")
        with self.assertRaises(ValueError):
            audit_vehicle_envelope_overlaps_v378(
                make_run(), vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths
            )

    def test_requires_synchronized_timestamps(self):
        run = make_run()
        rows = dict(run.samples_by_car)
        rows["C17"] = (rows["C17"][0], LateralMotionSampleV377(0.6, 1.0, 100.0, 0.0))
        lengths, widths = self.dimensions()
        with self.assertRaises(ValueError):
            audit_vehicle_envelope_overlaps_v378(
                LateralMotionRunV377(run.circuit_length_m, rows),
                vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths
            )


if __name__ == "__main__":
    unittest.main()
