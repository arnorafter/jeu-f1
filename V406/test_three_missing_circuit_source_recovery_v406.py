"""V406 — recovery tests for the three missing current-layout centreline sources.

Widths are recorded as official/reference minima only. They are NOT expanded into
per-station edge profiles and do not authorize production duel geometry.
"""
import json
import math
import unittest
from pathlib import Path

from V115.circuit_geometry_v115 import audit_circuit_geometry_v115


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "V406" / "three_missing_circuit_source_recovery_v406.json"


class V406ThreeMissingCircuitSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = json.loads(SOURCE.read_text(encoding="utf-8"))
        cls.tracks = {row["official_gp"]: row for row in cls.payload["tracks"]}

    def test_exactly_the_three_missing_circuits_are_present(self):
        self.assertEqual(set(self.tracks), {"Abu Dhabi", "Zandvoort", "Imola"})

    def test_source_polylines_are_closed_and_match_frozen_game_lengths(self):
        # V115 references are intentionally duplicated here as the pinned
        # acceptance values; the source points remain geographic lon/lat.
        references = {
            "Abu Dhabi": 5292.749,
            "Zandvoort": 4255.441,
            "Imola": 4898.161,
        }
        radius = 6371000.0
        for gp, row in self.tracks.items():
            points = row["coordinates_lon_lat"]
            self.assertGreaterEqual(len(points), 50)
            self.assertEqual(points[0], points[-1], gp)
            self.assertLess(abs(row["source_length_m"] - references[gp]) / references[gp], 0.01)
            self.assertLess(abs(row["computed_polyline_length_m"] - references[gp]) / references[gp], 0.01)
            self.assertIn(row["direction"], {"CLOCKWISE", "ANTI_CLOCKWISE"})
            self.assertGreater(row["reference_width_m"], 0)

    def test_widths_are_not_misrepresented_as_measured_profiles(self):
        for row in self.tracks.values():
            self.assertEqual(row["width_profile_status"],
                             "REFERENCE_ONLY_NOT_A_STATION_BY_STATION_PROFILE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
