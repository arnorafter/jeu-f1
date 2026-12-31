"""Tests for V380 bounded continuous lateral tracking."""
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V380.continuous_lateral_motion_v380 import track_lateral_solution_v380
from V379.lateral_overlap_resolution_v379 import resolve_lateral_overlaps_v379
from V378.vehicle_envelope_overlap_v378 import audit_vehicle_envelope_overlaps_v378


def make_run(desired_offset=1.0, count=21, dt=0.1):
    source, desired = {}, {}
    for i in range(18):
        cid = f"C{i:02d}"
        source[cid] = tuple(
            LateralMotionSampleV377(k * dt, 100.0 + k, 120.0, 0.0)
            for k in range(count)
        )
        desired[cid] = tuple(
            LateralMotionSampleV377(k * dt, 100.0 + k, 120.0, desired_offset)
            for k in range(count)
        )
    return LateralMotionRunV377(5000.0, source), LateralMotionRunV377(5000.0, desired)


class V380Tests(unittest.TestCase):
    def inputs(self, speed=2.0, accel=1.0):
        ids = {f"C{i:02d}" for i in range(18)}
        return ({cid: speed for cid in ids}, {cid: accel for cid in ids})

    def test_acceleration_and_speed_are_bounded(self):
        source, desired = make_run(count=6)
        speeds, accels = self.inputs()
        result = track_lateral_solution_v380(
            source, desired, max_lateral_speed_mps_by_car=speeds,
            max_lateral_accel_mps2_by_car=accels,
        )
        rows = result.dynamics_by_car["C00"]
        for first, second in zip(rows, rows[1:]):
            dt = second.timestamp_s - first.timestamp_s
            self.assertLessEqual(abs(second.lateral_velocity_mps), 2.0 + 1e-9)
            self.assertLessEqual(
                abs(second.lateral_velocity_mps - first.lateral_velocity_mps),
                1.0 * dt + 1e-9,
            )
        self.assertGreater(rows[-1].lateral_offset_m, 0.0)
        self.assertLess(rows[-1].lateral_offset_m, 1.0)

    def test_reaches_stationary_target_without_crossing(self):
        source, desired = make_run(count=101, dt=0.1)
        speeds, accels = self.inputs(speed=3.0, accel=2.0)
        result = track_lateral_solution_v380(
            source, desired, max_lateral_speed_mps_by_car=speeds,
            max_lateral_accel_mps2_by_car=accels,
        )
        rows = result.dynamics_by_car["C00"]
        self.assertAlmostEqual(rows[-1].lateral_offset_m, 1.0, places=8)
        self.assertTrue(all(0.0 <= row.lateral_offset_m <= 1.0 for row in rows))

    def test_rejects_unsynchronized_streams(self):
        source, desired = make_run()
        rows = dict(desired.samples_by_car)
        rows["C17"] = (rows["C17"][0],) + rows["C17"][2:]
        speeds, accels = self.inputs()
        with self.assertRaises(ValueError):
            track_lateral_solution_v380(
                source, LateralMotionRunV377(5000.0, rows),
                max_lateral_speed_mps_by_car=speeds,
                max_lateral_accel_mps2_by_car=accels,
            )

    def test_rejects_missing_acceleration_input(self):
        source, desired = make_run()
        speeds, accels = self.inputs()
        accels.pop("C17")
        with self.assertRaises(ValueError):
            track_lateral_solution_v380(
                source, desired, max_lateral_speed_mps_by_car=speeds,
                max_lateral_accel_mps2_by_car=accels,
            )


    def test_v379_solution_followed_and_reaudited_by_v378(self):
        ids = {f"C{i:02d}" for i in range(18)}
        source_rows = {}
        for i in range(18):
            cid = f"C{i:02d}"
            distance = 100.0 if i < 2 else 300.0 + i * 100.0
            source_rows[cid] = tuple(
                LateralMotionSampleV377(k * 0.1, distance, 120.0, 0.0 if i < 2 else 10.0 + i)
                for k in range(101)
            )
        source = LateralMotionRunV377(10000.0, source_rows)
        lengths = {cid: 4.0 for cid in ids}
        widths = {cid: 2.0 for cid in ids}
        budgets = {cid: 1.0 for cid in ids}
        resolution = resolve_lateral_overlaps_v379(
            source, vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths,
            max_lateral_adjustment_m_by_car=budgets,
        )
        speeds = {cid: 3.0 for cid in ids}
        accels = {cid: 2.0 for cid in ids}
        followed = track_lateral_solution_v380(
            source, resolution.run, max_lateral_speed_mps_by_car=speeds,
            max_lateral_accel_mps2_by_car=accels,
        )
        final_rows = {
            cid: (rows[-1],) for cid, rows in followed.run.samples_by_car.items()
        }
        final_run = LateralMotionRunV377(10000.0, final_rows)
        audit = audit_vehicle_envelope_overlaps_v378(
            final_run, vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths
        )
        self.assertEqual(audit.overlaps, ())
        self.assertAlmostEqual(followed.run.samples_by_car['C00'][-1].lateral_offset_m, -1.0, places=2)
        self.assertAlmostEqual(followed.run.samples_by_car['C01'][-1].lateral_offset_m, 1.0, places=2)


if __name__ == "__main__":
    unittest.main()
