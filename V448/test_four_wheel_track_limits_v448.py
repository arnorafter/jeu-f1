"""V448 tests for explicit four-wheel track-edge counting."""
import math
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V393.track_frame_duel_geometry_v393 import (
    TrackCentrelinePointV393, TrackGeometryV393, audit_track_frame_duel_v393,
)
from V448.four_wheel_track_limits_v448 import audit_four_wheel_track_limits_v448

IDS = tuple(f"C{i:02d}" for i in range(18))
TIMES = (0.0, 0.5, 1.0, 1.5, 2.0)


def circular_track(radius=100.0, count=360, half_width=5.0):
    length = 2.0 * math.pi * radius
    points = tuple(
        TrackCentrelinePointV393(
            length * i / count,
            radius * math.cos(2 * math.pi * i / count),
            radius * math.sin(2 * math.pi * i / count),
            half_width, half_width,
        )
        for i in range(count)
    )
    return TrackGeometryV393(length, points)


def make_run(track, attacker_offsets=(0.0,) * 5):
    rows = {}
    for index, cid in enumerate(IDS):
        if cid == "C00":
            distances, offsets = (100.0, 105.0, 110.0, 115.0, 120.0), attacker_offsets
        elif cid == "C01":
            distances, offsets = (103.0, 108.0, 113.0, 118.0, 123.0), (0.0,) * 5
        else:
            base = 500.0 + index * 10.0
            distances, offsets = tuple(base + i * 5.0 for i in range(5)), (0.0,) * 5
        rows[cid] = tuple(
            LateralMotionSampleV377(t, s, 180.0, off)
            for t, s, off in zip(TIMES, distances, offsets)
        )
    return LateralMotionRunV377(track.circuit_length_m, rows)


def run_audit(track, run):
    duel = audit_track_frame_duel_v393(
        run, track, attacker_id="C00", defender_id="C01",
        vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
        vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
    )
    result = audit_four_wheel_track_limits_v448(
        run, track, duel,
        wheelbase_m_by_car={cid: 2.8 for cid in IDS},
        axle_track_width_m_by_car={cid: 1.6 for cid in IDS},
    )
    return duel, result


class V448Tests(unittest.TestCase):
    def test_centreline_car_has_four_wheels_inside(self):
        track = circular_track()
        _, result = run_audit(track, make_run(track))
        attacker = [row for row in result.frames if row.car_id == "C00"]
        self.assertTrue(all(row.outside_wheel_count == 0 for row in attacker))
        self.assertTrue(result.sampled_rule_passed)

    def test_one_wheel_outside_is_tolerated(self):
        track = circular_track()
        # The middle two poses yaw slightly in opposite directions. The
        # front/rear wheel positions therefore separate laterally: one wheel
        # can cross the boundary without treating the whole axle as outside.
        run = make_run(track, (3.2, 4.1, 4.1, 3.2, 3.2))
        _, result = run_audit(track, run)
        attacker = [row for row in result.frames if row.car_id == "C00"]
        self.assertTrue(any(row.outside_wheel_count == 1 for row in attacker),
                        [row.outside_wheel_count for row in attacker])
        self.assertTrue(all(row.outside_wheel_count <= 1 for row in attacker),
                        [row.outside_wheel_count for row in attacker])
        self.assertTrue(result.sampled_rule_passed)

    def test_two_or_more_wheels_outside_is_a_rule_violation(self):
        track = circular_track()
        _, result = run_audit(track, make_run(track, (4.8,) * 5))
        attacker = [row for row in result.frames if row.car_id == "C00"]
        self.assertTrue(all(row.outside_wheel_count >= 2 for row in attacker))
        self.assertTrue(all(row.rule_violation for row in attacker))
        self.assertFalse(result.sampled_rule_passed)

    def test_missing_widths_are_unknown_not_a_pass(self):
        track = circular_track()
        no_widths = TrackGeometryV393(
            track.circuit_length_m,
            tuple(TrackCentrelinePointV393(p.distance_m, p.x_m, p.y_m)
                  for p in track.points),
        )
        with self.assertRaises(ValueError):
            run_audit(no_widths, make_run(no_widths))

    def test_requires_distinct_wheelbase_and_track_width_for_all_cars(self):
        track = circular_track()
        run = make_run(track)
        duel = audit_track_frame_duel_v393(
            run, track, attacker_id="C00", defender_id="C01",
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
        )
        with self.assertRaises(ValueError):
            audit_four_wheel_track_limits_v448(
                run, track, duel,
                wheelbase_m_by_car={cid: 2.8 for cid in IDS if cid != "C17"},
                axle_track_width_m_by_car={cid: 1.6 for cid in IDS},
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
