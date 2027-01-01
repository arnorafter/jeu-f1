"""V402 — adaptive temporal refinement regression tests on Hockenheim geometry."""
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V394.track_geometry_loader_v394 import load_track_geometry_v394
from V402.track_duel_temporal_refinement_v402 import audit_refined_track_duel_v402

IDS = tuple(f"C{i:02d}" for i in range(18))
STATIONS = (100.0, 900.0, 1800.0, 2700.0, 3600.0, 4500.0)
TIMES = tuple(float(i) for i in range(len(STATIONS)))


def make_run(length):
    rows = {}
    for index, car_id in enumerate(IDS):
        if car_id == "C00":
            distances = STATIONS
        elif car_id == "C01":
            distances = tuple(x + 8.0 for x in STATIONS)
        else:
            distances = tuple((500.0 + index * 120.0 + i * 7.0) % length for i in range(len(STATIONS)))
        rows[car_id] = tuple(
            LateralMotionSampleV377(t, d, 180.0, 0.0)
            for t, d in zip(TIMES, distances)
        )
    return LateralMotionRunV377(length, rows)


class V402TemporalRefinementTests(unittest.TestCase):
    def setUp(self):
        self.track = load_track_geometry_v394("Hockenheim", allow_unvalidated=True)
        self.run = make_run(self.track.geometry.circuit_length_m)
        self.lengths = {car_id: 4.5 for car_id in IDS}
        self.widths = {car_id: 2.0 for car_id in IDS}

    def test_refines_multiple_track_sections_with_shared_timestamps(self):
        result = audit_refined_track_duel_v402(
            self.run, self.track.geometry, attacker_id="C00", defender_id="C01",
            vehicle_length_m_by_car=self.lengths, vehicle_width_m_by_car=self.widths,
            max_relative_step_m=1.0,
        )
        self.assertEqual(result.original_interval_count, 5)
        self.assertGreater(result.refined_interval_count, result.original_interval_count)
        self.assertEqual(result.audit.checked_timestamps, result.refined_interval_count + 1)
        self.assertEqual(result.audit.overlap_count, 0)
        self.assertFalse(result.continuous_collision_certified)
        self.assertTrue(all(frame.attacker_within_track is not None
                            and frame.defender_within_track is not None
                            for frame in result.audit.frames))

    def test_rejects_non_positive_or_non_finite_refinement_step(self):
        for step in (0.0, -1.0, float("nan"), float("inf")):
            with self.subTest(step=step), self.assertRaises(ValueError):
                audit_refined_track_duel_v402(
                    self.run, self.track.geometry, attacker_id="C00", defender_id="C01",
                    vehicle_length_m_by_car=self.lengths, vehicle_width_m_by_car=self.widths,
                    max_relative_step_m=step,
                )

    def test_rejects_unsynchronized_car_streams(self):
        broken = dict(self.run.samples_by_car)
        broken["C17"] = broken["C17"][:-1]
        run = LateralMotionRunV377(self.run.circuit_length_m, broken)
        with self.assertRaises(ValueError):
            audit_refined_track_duel_v402(
                run, self.track.geometry, attacker_id="C00", defender_id="C01",
                vehicle_length_m_by_car=self.lengths, vehicle_width_m_by_car=self.widths,
                max_relative_step_m=1.0,
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
