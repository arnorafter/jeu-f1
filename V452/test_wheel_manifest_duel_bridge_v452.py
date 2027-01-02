"""V452 integration tests; all vehicle records are synthetic QA fixtures."""
import math
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V393.track_frame_duel_geometry_v393 import (
    TrackCentrelinePointV393, TrackGeometryV393,
)
from V450.vehicle_wheel_geometry_manifest_v450 import VehicleWheelGeometryEvidenceV450
from V452.wheel_manifest_duel_bridge_v452 import audit_duel_with_wheel_manifest_v452

IDS = tuple(f"C{i:02d}" for i in range(18))


def track_fixture():
    radius, count = 100.0, 64
    length = 2.0 * math.pi * radius
    points = tuple(
        TrackCentrelinePointV393(
            length * i / count,
            radius * math.cos(2 * math.pi * i / count),
            radius * math.sin(2 * math.pi * i / count),
            5.0, 5.0,
        )
        for i in range(count)
    )
    return TrackGeometryV393(length, points)


def run_fixture(track):
    samples = {}
    for i, car_id in enumerate(IDS):
        if car_id == "C00":
            stations, offsets = (100.0, 105.0, 110.0), (-1.0, -1.0, -1.0)
        elif car_id == "C01":
            stations, offsets = (103.0, 108.0, 113.0), (1.0, 1.0, 1.0)
        else:
            base = 400.0 + i * 8.0
            stations, offsets = (base, base + 5.0, base + 10.0), (0.0, 0.0, 0.0)
        samples[car_id] = tuple(
            LateralMotionSampleV377(t, s, 180.0, lateral)
            for t, s, lateral in zip((0.0, 0.5, 1.0), stations, offsets)
        )
    return LateralMotionRunV377(track.circuit_length_m, samples)


def records():
    return tuple(
        VehicleWheelGeometryEvidenceV450(
            car_id, 4.5, 2.0, "Synthetic QA fixture",
            f"fixture-{car_id}.json", "QA-only", f"QA vehicle {car_id}",
            "test-only", "a" * 64,
        )
        for car_id in IDS
    )


class V452Tests(unittest.TestCase):
    def setUp(self):
        self.track = track_fixture()
        self.run = run_fixture(self.track)
        self.lengths = {car_id: 5.0 for car_id in IDS}
        self.widths = {car_id: 2.0 for car_id in IDS}

    def audit(self, roster=IDS, evidence=None):
        return audit_duel_with_wheel_manifest_v452(
            self.run, self.track,
            attacker_id="C00", defender_id="C01",
            vehicle_length_m_by_car=self.lengths,
            vehicle_width_m_by_car=self.widths,
            roster_ids=roster,
            wheel_geometry_records=records() if evidence is None else evidence,
        )

    def test_manifest_dimensions_reach_v393_wheel_counter(self):
        result = self.audit()
        self.assertEqual(result.checked_timestamps, 3)
        self.assertTrue(all(
            frame.attacker_wheels_outside_track is not None
            and frame.defender_wheels_outside_track is not None
            for frame in result.frames
        ))

    def test_preserves_exact_18_car_roster_order(self):
        result = self.audit()
        self.assertEqual(result.attacker_id, "C00")
        self.assertEqual(result.defender_id, "C01")

    def test_rejects_incomplete_manifest(self):
        with self.assertRaisesRegex(ValueError, "exactly one"):
            self.audit(evidence=records()[:-1])

    def test_rejects_roster_that_differs_from_simulation(self):
        wrong = ("OTHER",) + IDS[1:]
        with self.assertRaisesRegex(ValueError, "must match"):
            self.audit(roster=wrong)

    def test_rejects_missing_or_invalid_wheel_dimensions(self):
        bad = list(records())
        item = bad[0]
        bad[0] = VehicleWheelGeometryEvidenceV450(
            item.car_id, 0.0, item.wheel_track_m, item.issuing_body,
            item.source_file, item.revision_date, item.vehicle_specification,
            item.licence, item.sha256,
        )
        with self.assertRaisesRegex(ValueError, "finite and positive"):
            self.audit(evidence=bad)

    def test_rejects_malformed_dimension_types(self):
        bad = list(records())
        item = bad[0]
        bad[0] = VehicleWheelGeometryEvidenceV450(
            item.car_id, True, item.wheel_track_m, item.issuing_body,
            item.source_file, item.revision_date, item.vehicle_specification,
            item.licence, item.sha256,
        )
        with self.assertRaisesRegex(ValueError, "numeric value"):
            self.audit(evidence=bad)


if __name__ == "__main__":
    unittest.main(verbosity=2)
