"""V448 tests for explicit four-wheel track-edge counting."""
import math
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V393.track_frame_duel_geometry_v393 import (
    TrackCentrelinePointV393, TrackGeometryV393, audit_track_frame_duel_v393,
)
from V448.four_wheel_track_limits_v448 import audit_four_wheel_track_limits_v448

IDS = tuple(f"C{i:02d}" for i in range(18))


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


def make_run(track, attacker_offset=0.0, defender_offset=0.0):
    rows = {}
    for index, cid in enumerate(IDS):
        if cid == "C00":
            distances, offset = (100.0, 105.0, 110.0), attacker_offset
        elif cid == "C01":
            distances, offset = (103.0, 108.0, 113.0), defender_offset
        else:
            base = 500.0 + index * 10.0
            distances, offset = (base, base + 5.0, base + 10.0), 0.0
        rows[cid] = tuple(
            LateralMotionSampleV377(t, s, 180.0, offset)
            for t, s in zip((0.0, 0.5, 1.0), distances)
        )
    return LateralMotionRunV377(track.circuit_length_m, rows)


class V448Tests(unittest.TestCase):
    def audit(self, offset):
        track = circular_track()
        run = make_run(track, attacker_offset=offset)
        duel = audit_track_frame_duel_v393(
            run, track, attacker_id="C00", defender_id="C01",
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
        )
        return audit_four_wheel_track_limits_v448(
            run, track, duel,
            wheelbase_m_by_car={cid: 2.8 for cid in IDS},
            axle_track_width_m_by_car={cid: 1.6 for cid in IDS},
        )

    def test_centreline_car_has_four_wheels_inside(self):
        result = self.audit(0.0)
        attacker = [row for row in result.frames if row.car_id == "C00"]
        self.assertTrue(all(row.outside_wheel_count == 0 for row in attacker))
        self.assertTrue(result.sampled_rule_passed)

    def test_one_wheel_outside_is_tolerated(self):
        # A small offset beyond the edge on one side puts the two right wheels
        # out, so this test uses a narrow yawed trajectory to isolate one wheel.
        track = circular_track()
        rows = {}
        for index, cid in enumerate(IDS):
            if cid == "C00":
                samples = (
                    LateralMotionSampleV377(0.0, 100.0, 180.0, 4.15),
                    LateralMotionSampleV377(0.5, 105.0, 180.0, 4.15),
                    LateralMotionSampleV377(1.0, 110.0, 180.0, 4.15),
                )
            elif cid == "C01":
                samples = tuple(LateralMotionSampleV377(t, s, 180.0, 0.0)
                                for t, s in zip((0.0, 0.5, 1.0), (103.0, 108.0, 113.0)))
            else:
                base = 500.0 + index * 10.0
                samples = tuple(LateralMotionSampleV377(t, s, 180.0, 0.0)
                                for t, s in zip((0.0, 0.5, 1.0), (base, base+5, base+10)))
            rows[cid] = samples
        run = LateralMotionRunV377(track.circuit_length_m, rows)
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
        counts = [row.outside_wheel_count for row in result.frames if row.car_id == "C00"]
        self.assertTrue(all(count <= 1 for count in counts))
        self.assertTrue(result.sampled_rule_passed)

    def test_two_or_more_wheels_outside_is_a_rule_violation(self):
        result = self.audit(4.8)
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
        run = make_run(no_widths)
        duel = audit_track_frame_duel_v393(
            run, no_widths, attacker_id="C00", defender_id="C01",
            vehicle_length_m_by_car={cid: 4.5 for cid in IDS},
            vehicle_width_m_by_car={cid: 2.0 for cid in IDS},
        )
        with self.assertRaises(ValueError):
            audit_four_wheel_track_limits_v448(
                run, no_widths, duel,
                wheelbase_m_by_car={cid: 2.8 for cid in IDS},
                axle_track_width_m_by_car={cid: 1.6 for cid in IDS},
            )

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
