"""Tests for V380 continuous lateral speed limiting."""
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V378.vehicle_envelope_overlap_v378 import audit_vehicle_envelope_overlaps_v378
from V380.continuous_lateral_rate_limit_v380 import enforce_lateral_speed_limits_v380


def make_run():
    samples = {}
    for i in range(18):
        cid = f"C{i:02d}"
        initial = 0.0 if i == 0 else 10.0 + i
        final = 2.0 if i == 0 else initial
        samples[cid] = (
            LateralMotionSampleV377(0.0, 100.0 + i * 100.0, 180.0, initial),
            LateralMotionSampleV377(0.5, 102.0 + i * 100.0, 181.0, final),
            LateralMotionSampleV377(1.0, 104.0 + i * 100.0, 182.0, final),
        )
    # Make C00/C01 longitudinally close at both frames, while other pairs remain apart.
    samples["C01"] = (
        LateralMotionSampleV377(0.0, 100.0, 180.0, 0.0),
        LateralMotionSampleV377(0.5, 102.0, 181.0, 0.0),
        LateralMotionSampleV377(1.0, 104.0, 182.0, 0.0),
    )
    return LateralMotionRunV377(10000.0, samples)


class V380Tests(unittest.TestCase):
    def test_rate_limit_is_respected_and_residual_reported(self):
        run = make_run()
        limits = {f"C{i:02d}": 1.0 for i in range(18)}
        result = enforce_lateral_speed_limits_v380(
            run, max_lateral_speed_mps_by_car=limits
        )
        c00 = result.run.samples_by_car["C00"]
        self.assertEqual([x.lateral_offset_m for x in c00], [0.0, 0.5, 1.0])
        self.assertEqual(result.max_observed_lateral_speed_mps_by_car["C00"], 1.0)
        self.assertEqual(len(result.violations), 2)
        self.assertEqual(result.adjusted_samples, 2)

    def test_stream_without_excessive_delta_is_unchanged(self):
        run = make_run()
        limits = {f"C{i:02d}": 100.0 for i in range(18)}
        result = enforce_lateral_speed_limits_v380(
            run, max_lateral_speed_mps_by_car=limits
        )
        self.assertEqual(result.violations, ())
        for cid in run.samples_by_car:
            self.assertEqual(
                tuple(x.lateral_offset_m for x in result.run.samples_by_car[cid]),
                tuple(x.lateral_offset_m for x in run.samples_by_car[cid]),
            )

    def test_output_remains_compatible_with_v378_audit(self):
        run = make_run()
        limits = {f"C{i:02d}": 1.0 for i in range(18)}
        result = enforce_lateral_speed_limits_v380(
            run, max_lateral_speed_mps_by_car=limits
        )
        lengths = {cid: 4.0 for cid in limits}
        widths = {cid: 2.0 for cid in limits}
        audit = audit_vehicle_envelope_overlaps_v378(
            result.run, vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths
        )
        self.assertEqual(audit.checked_timestamps, 3)
        self.assertEqual(audit.checked_pairs_per_timestamp, 153)

    def test_rejects_unsynchronized_streams(self):
        run = make_run()
        rows = dict(run.samples_by_car)
        rows["C17"] = rows["C17"][:-1]
        limits = {f"C{i:02d}": 1.0 for i in range(18)}
        with self.assertRaises(ValueError):
            enforce_lateral_speed_limits_v380(
                LateralMotionRunV377(run.circuit_length_m, rows),
                max_lateral_speed_mps_by_car=limits,
            )

    def test_rejects_invalid_speed_limit(self):
        run = make_run()
        limits = {f"C{i:02d}": 1.0 for i in range(18)}
        limits["C00"] = 0.0
        with self.assertRaises(ValueError):
            enforce_lateral_speed_limits_v380(
                run, max_lateral_speed_mps_by_car=limits
            )


if __name__ == "__main__":
    unittest.main()
