import unittest
from pathlib import Path

from V375.full_calendar_track_catalogue_v375 import load_full_calendar_tracks_v375
from V375.track_orientation_audit_v375 import (
    SOURCE_ORDER_IS_RACE_DIRECTION,
    SOURCE_ORDER_OPPOSES_RACE_DIRECTION,
    UNVERIFIED,
    OrientationRecordV375,
    audit_orientation_v375,
    race_ordered_points_and_widths_v375,
    signed_polygon_area_v375,
    load_orientation_records_v375,
)

ROOT = Path(__file__).resolve().parents[1]


class TrackOrientationAuditTestsV375(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tracks = load_full_calendar_tracks_v375(
            ROOT / "V141" / "tumftm_track_centerlines_v141.json",
            ROOT / "V361" / "expanded_missing_circuit_centerlines_v361.json",
        )

    def test_all_18_sources_match_evidence_backed_race_direction(self):
        records = load_orientation_records_v375(
            ROOT / "V375" / "track_orientation_status_v375.json"
        )
        self.assertEqual(set(records), set(self.tracks))
        for gp, track in self.tracks.items():
            record = records[gp]
            audit = audit_orientation_v375(track.geometry, record)
            self.assertIn(audit.source_winding, {"CLOCKWISE", "COUNTERCLOCKWISE"}, gp)
            self.assertEqual(audit.source_order_status,
                             SOURCE_ORDER_IS_RACE_DIRECTION, gp)
            self.assertTrue(audit.race_direction_trusted, gp)
            expected_winding = "CLOCKWISE" if gp not in {"Abu Dhabi", "Brazil", "Imola", "États-Unis"} else "COUNTERCLOCKWISE"
            self.assertEqual(audit.source_winding, expected_winding, gp)
            points, widths = race_ordered_points_and_widths_v375(
                track.geometry, record, track.track_widths_lr_m
            )
            self.assertEqual(points, track.geometry.points_xy_m, gp)
            self.assertEqual(widths, track.track_widths_lr_m, gp)

    def test_no_registry_means_direction_remains_unverified(self):
        track = self.tracks["Hockenheim"]
        audit = audit_orientation_v375(track.geometry)
        self.assertEqual(audit.source_order_status, UNVERIFIED)
        self.assertFalse(audit.race_direction_trusted)

    def test_signed_area_reports_source_point_order_only(self):
        ccw = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
        cw = tuple(reversed(ccw))
        self.assertGreater(signed_polygon_area_v375(ccw), 0)
        self.assertLess(signed_polygon_area_v375(cw), 0)

    def test_unverified_direction_blocks_race_ordered_left_right_data(self):
        track = self.tracks["Hockenheim"]
        with self.assertRaisesRegex(ValueError, "race direction unverified"):
            race_ordered_points_and_widths_v375(
                track.geometry, OrientationRecordV375(), track.track_widths_lr_m
            )

    def test_verified_source_order_is_used_without_mutation(self):
        track = self.tracks["Hockenheim"]
        points, widths = race_ordered_points_and_widths_v375(
            track.geometry,
            OrientationRecordV375(
                SOURCE_ORDER_IS_RACE_DIRECTION,
                "FIA circuit map checked against the source start/finish and lap direction",
            ),
            track.track_widths_lr_m,
        )
        self.assertEqual(points, track.geometry.points_xy_m)
        self.assertEqual(widths, track.track_widths_lr_m)

    def test_reversed_source_order_reverses_points_and_swaps_width_sides(self):
        track = self.tracks["Hockenheim"]
        original = track.track_widths_lr_m
        points, widths = race_ordered_points_and_widths_v375(
            track.geometry,
            OrientationRecordV375(
                SOURCE_ORDER_OPPOSES_RACE_DIRECTION,
                "Independent map comparison: source point order is opposite to race direction",
            ),
            original,
        )
        self.assertEqual(points, tuple(reversed(track.geometry.points_xy_m)))
        self.assertEqual(widths, tuple((right, left) for left, right in reversed(original)))

    def test_verified_record_requires_nonempty_evidence(self):
        with self.assertRaisesRegex(ValueError, "requires explicit evidence"):
            OrientationRecordV375(SOURCE_ORDER_IS_RACE_DIRECTION, " ").validate()

    def test_unverified_record_cannot_claim_evidence(self):
        with self.assertRaisesRegex(ValueError, "cannot claim evidence"):
            OrientationRecordV375(UNVERIFIED, "some source").validate()


if __name__ == "__main__":
    unittest.main(verbosity=2)
