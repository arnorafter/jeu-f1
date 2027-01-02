"""V393 tests: explicit track-frame conversion and two-car duel geometry."""
import math
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V393.track_frame_duel_geometry_v393 import (
    TrackCentrelinePointV393, TrackGeometryV393, audit_track_frame_duel_v393,
    _wheels_outside_track_v393,
)

IDS = tuple(f"C{i:02d}" for i in range(18))


def circular_track(radius=100.0, count=64):
    length = 2.0 * math.pi * radius
    points = tuple(
        TrackCentrelinePointV393(length * i / count,
                                 radius * math.cos(2 * math.pi * i / count),
                                 radius * math.sin(2 * math.pi * i / count))
        for i in range(count)
    )
    return TrackGeometryV393(length, points)


def make_run(track, attacker_offsets=(-1.0, -1.0, -1.0),
             defender_offsets=(1.0, 1.0, 1.0), station_gap=3.0,
             station_start=100.0):
    data = {}
    times = (0.0, 0.5, 1.0)
    for index, cid in enumerate(IDS):
        if cid == "C00":
            offsets = attacker_offsets
            stations = (station_start, station_start + 5.0, station_start + 10.0)
        elif cid == "C01":
            offsets = defender_offsets
            stations = tuple(s + station_gap for s in (station_start, station_start + 5.0, station_start + 10.0))
        else:
            offsets = (0.0, 0.0, 0.0)
            base = 400.0 + index * 8.0
            stations = (base, base + 5.0, base + 10.0)
        data[cid] = tuple(
            LateralMotionSampleV377(t, s, 180.0, lateral)
            for t, s, lateral in zip(times, stations, offsets)
        )
    return LateralMotionRunV377(track.circuit_length_m, data)


class V393Tests(unittest.TestCase):
    def dimensions(self, length=4.5, width=2.0):
        return ({cid: length for cid in IDS}, {cid: width for cid in IDS})

    def test_left_corner_maps_positive_lateral_to_right_and_identifies_inside(self):
        track = circular_track()
        run = make_run(track)
        lengths, widths = self.dimensions()
        audit = audit_track_frame_duel_v393(
            run, track, attacker_id="C00", defender_id="C01",
            vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths,
        )
        frame = audit.frames[1]
        self.assertEqual(frame.turn_direction, "left")
        self.assertEqual(frame.inside_car_id, "C00")
        self.assertEqual(frame.outside_car_id, "C01")
        # A left-turn centreline has its inside to the left (negative V377 offset).
        a, b = audit.world_poses_by_car["C00"][1], audit.world_poses_by_car["C01"][1]
        self.assertLess(math.hypot(a.x_m, a.y_m), math.hypot(b.x_m, b.y_m))

    def test_two_car_rectangle_overlap_is_reported_in_track_world_frame(self):
        track = circular_track()
        run = make_run(track, attacker_offsets=(-0.6,) * 3,
                       defender_offsets=(0.6,) * 3, station_gap=2.5)
        lengths, widths = self.dimensions(length=5.0, width=2.0)
        audit = audit_track_frame_duel_v393(
            run, track, attacker_id="C00", defender_id="C01",
            vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths,
        )
        self.assertTrue(audit.frames[1].longitudinal_overlap)
        self.assertTrue(audit.frames[1].lateral_overlap)
        self.assertTrue(audit.frames[1].rectangles_overlap)

    def test_right_corner_reverses_inside_outside_sign(self):
        base = circular_track()
        points = tuple(
            TrackCentrelinePointV393(p.distance_m, p.x_m, -p.y_m)
            for p in base.points
        )
        track = TrackGeometryV393(base.circuit_length_m, points)
        run = make_run(track, attacker_offsets=(1.0,) * 3,
                       defender_offsets=(-1.0,) * 3)
        lengths, widths = self.dimensions()
        audit = audit_track_frame_duel_v393(
            run, track, attacker_id="C00", defender_id="C01",
            vehicle_length_m_by_car=lengths, vehicle_width_m_by_car=widths,
        )
        frame = audit.frames[1]
        self.assertEqual(frame.turn_direction, "right")
        self.assertEqual(frame.inside_car_id, "C00")
        self.assertEqual(frame.outside_car_id, "C01")

    def test_one_wheel_outside_is_tolerated_but_two_are_not(self):
        track = TrackGeometryV393(100.0, (
            TrackCentrelinePointV393(0.0, 0.0, 0.0, 5.0, 5.0),
            TrackCentrelinePointV393(50.0, 50.0, 0.0, 5.0, 5.0),
        ))
        heading = (math.cos(math.pi / 6), math.sin(math.pi / 6))
        one_out = _wheels_outside_track_v393(
            track, 10.0, 4.2, heading, 4.5, 2.0
        )
        two_or_more_out = _wheels_outside_track_v393(
            track, 10.0, 4.8, heading, 4.5, 2.0
        )
        self.assertEqual(one_out, 1)
        self.assertLess(one_out, 2)
        self.assertGreaterEqual(two_or_more_out, 2)

    def test_each_axle_uses_track_width_at_its_own_longitudinal_station(self):
        track = TrackGeometryV393(100.0, (
            TrackCentrelinePointV393(0.0, 0.0, 0.0, 6.0, 6.0),
            TrackCentrelinePointV393(20.0, 20.0, 0.0, 6.0, 6.0),
            TrackCentrelinePointV393(22.75, 22.75, 0.0, 5.0, 6.0),
            TrackCentrelinePointV393(25.0, 25.0, 0.0, 4.0, 6.0),
            TrackCentrelinePointV393(27.25, 27.25, 0.0, 3.0, 6.0),
            TrackCentrelinePointV393(50.0, 50.0, 0.0, 3.0, 6.0),
        ))
        # The front-right wheel is outside the narrower edge at its own
        # station; the rear-right wheel remains inside the wider edge.
        count = _wheels_outside_track_v393(
            track, 25.0, 3.0, (1.0, 0.0), 4.5, 2.0
        )
        self.assertEqual(count, 1)

    def test_rejects_missing_centreline_or_vehicle_data(self):
        track = circular_track()
        run = make_run(track)
        lengths, widths = self.dimensions()
        with self.assertRaises(ValueError):
            audit_track_frame_duel_v393(
                run, track, attacker_id="C00", defender_id="C01",
                vehicle_length_m_by_car={k: v for k, v in lengths.items() if k != "C17"},
                vehicle_width_m_by_car=widths,
            )


if __name__ == "__main__":
    unittest.main()
