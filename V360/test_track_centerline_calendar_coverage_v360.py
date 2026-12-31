import json
import unittest
from unittest.mock import patch
from pathlib import Path

import track_centerline_calendar_coverage_v360 as coverage_v360
from track_centerline_calendar_coverage_v360 import audit_centerline_calendar_coverage_v360

ROOT = Path(__file__).resolve().parents[1]
OFFICIAL_GPS = (
    "Abu Dhabi", "Mexico", "Canada", "Brazil", "Australia", "Silverstone",
    "Monza", "Imola", "Espagne", "Autriche", "Hockenheim", "Nürburgring",
    "Zandvoort", "Japon", "Belgique", "Bahreïn", "États-Unis", "Chine",
)


class TrackCenterlineCalendarCoverageTestsV360(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dataset = json.loads(
            (ROOT / "V141" / "tumftm_track_centerlines_v141.json")
            .read_text(encoding="utf-8")
        )

    def test_real_v141_source_maps_twelve_of_eighteen_official_gps(self):
        report = audit_centerline_calendar_coverage_v360(self.dataset, OFFICIAL_GPS)
        self.assertEqual(report["status"], "partial")
        self.assertEqual(report["official_gp_count"], 18)
        self.assertEqual(report["source_track_count"], 12)
        self.assertEqual(report["mapped_centerline_count"], 12)
        self.assertEqual(
            report["missing_official_gps"],
            ["Silverstone", "Imola", "Hockenheim", "Nürburgring",
             "Belgique", "Bahreïn"],
        )
        self.assertEqual(report["unmapped_source_tracks"], [])

    def test_every_source_centerline_maps_to_one_distinct_official_gp(self):
        report = audit_centerline_calendar_coverage_v360(self.dataset, OFFICIAL_GPS)
        targets = [row["official_gp"] for row in report["mapping"]]
        self.assertEqual(len(targets), 12)
        self.assertEqual(len(set(targets)), 12)
        self.assertEqual(set(targets) | set(report["missing_official_gps"]), set(OFFICIAL_GPS))

    def test_unknown_source_track_is_reported_not_guessed(self):
        dataset = dict(self.dataset)
        dataset["tracks"] = list(self.dataset["tracks"]) + [
            {"circuit": "Unknown Circuit", "points": [], "point_count": 0}
        ]
        dataset["track_count"] = 13
        report = audit_centerline_calendar_coverage_v360(dataset, OFFICIAL_GPS)
        self.assertIn("Unknown Circuit", report["unmapped_source_tracks"])
        self.assertEqual(report["status"], "partial")

    def test_rejects_duplicate_source_names(self):
        dataset = dict(self.dataset)
        dataset["tracks"] = [dict(self.dataset["tracks"][0]),
                             dict(self.dataset["tracks"][0])]
        dataset["track_count"] = 2
        with self.assertRaises(ValueError):
            audit_centerline_calendar_coverage_v360(dataset, OFFICIAL_GPS)

    def test_rejects_duplicate_calendar_names(self):
        with self.assertRaises(ValueError):
            audit_centerline_calendar_coverage_v360(self.dataset, OFFICIAL_GPS + ("Monza",))

    def test_rejects_duplicate_official_mapping_target(self):
        dataset = {
            "track_count": 2,
            "tracks": [
                {"circuit": "Abu Dhabi"},
                {"circuit": "Second Abu Dhabi"},
            ],
        }
        with patch.dict(
            coverage_v360.SOURCE_TO_OFFICIAL_GP_V360,
            {"Second Abu Dhabi": "Abu Dhabi"},
        ):
            with self.assertRaises(ValueError):
                audit_centerline_calendar_coverage_v360(dataset, ("Abu Dhabi",))



if __name__ == "__main__":
    unittest.main(verbosity=2)
