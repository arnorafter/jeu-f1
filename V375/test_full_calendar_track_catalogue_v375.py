import unittest
from pathlib import Path

from V375.full_calendar_track_catalogue_v375 import load_full_calendar_tracks_v375

ROOT = Path(__file__).resolve().parents[1]


class FullCalendarCatalogueTestsV375(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tracks = load_full_calendar_tracks_v375(
            ROOT / "V141" / "tumftm_track_centerlines_v141.json",
            ROOT / "V361" / "expanded_missing_circuit_centerlines_v361.json",
        )

    def test_all_18_official_circuits_are_present(self):
        self.assertEqual(len(self.tracks), 18)
        self.assertEqual(len({t.official_gp for t in self.tracks.values()}), 18)

    def test_12_v141_plus_6_v361_source_split(self):
        self.assertEqual(sum(t.source_version == "V141" for t in self.tracks.values()), 12)
        self.assertEqual(sum(t.source_version == "V361" for t in self.tracks.values()), 6)

    def test_source_widths_are_kept_only_when_available(self):
        self.assertTrue(self.tracks["Hockenheim"].widths_available)
        self.assertEqual(len(self.tracks["Hockenheim"].track_widths_lr_m), 914)
        self.assertFalse(self.tracks["Imola"].widths_available)
        self.assertIsNone(self.tracks["Imola"].track_widths_lr_m)
        self.assertFalse(self.tracks["Monza"].widths_available)

    def test_every_track_has_positive_closed_geometry(self):
        for track in self.tracks.values():
            self.assertGreater(track.geometry.circuit_length_m, 0)
            self.assertGreaterEqual(track.geometry.segment_count, 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
