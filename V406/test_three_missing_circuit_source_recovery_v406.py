"""V406 — recovery tests for the three missing current-layout centreline sources.

Widths are recorded as official/reference minima only. They are NOT expanded into
per-station edge profiles and do not authorize production duel geometry.
"""
import json
import math
import unittest
from pathlib import Path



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


    def test_v420_official_imola_turn_metadata_is_complete_but_not_a_width_profile(self):
        source = ROOT / "V420" / "imola_official_turn_metadata_v420.json"
        payload = json.loads(source.read_text(encoding="utf-8"))
        self.assertEqual(payload["version"], "V420")
        self.assertEqual(payload["circuit"], "Imola")
        self.assertEqual(payload["direction"], "ANTI_CLOCKWISE")
        self.assertEqual(payload["official_car_length_m"], 4909)
        self.assertEqual(payload["published_track_width_range_m"], {"min": 10, "max": 15})
        turns = payload["turns"]
        self.assertEqual(len(turns), 21)
        self.assertEqual([row["turn"] for row in turns],
                         [f"T{i}" for i in range(1, 22)])
        for row in turns:
            self.assertGreater(row["height_m"], 0)
            self.assertGreater(row["length_m"], 0)
            if row["radius_published_as_variable"]:
                self.assertIsNone(row["radius_m"])
            else:
                self.assertGreater(row["radius_m"], 0)
        self.assertTrue(payload["width_profile"]["station_by_station_left_right_widths_available"] is False)
        self.assertEqual(payload["geometry_status"],
                         "HISTORICAL_2021_TURN_METADATA_AND_2025_F1_19_CORNER_REFERENCE_NO_LOCAL_EDGE_PROFILE")
        current = payload["current_f1_layout_reference"]
        self.assertEqual(current["numbered_f1_corners"], 19)
        self.assertEqual(current["applicability"], "CURRENT_F1_LAYOUT_REFERENCE")
        self.assertIn("must not be treated as a one-to-one", current["note"])


    def test_v423_distinguishes_historical_21_turn_table_from_current_19_corner_f1_map(self):
        payload = json.loads((ROOT / "V420" / "imola_official_turn_metadata_v420.json").read_text(encoding="utf-8"))
        current = payload["current_f1_layout_reference"]
        self.assertEqual(current["source"], "FIA 2025 Imola Circuit Map")
        self.assertEqual(current["numbered_f1_corners"], 19)
        self.assertEqual(payload["turns_count"], 21)
        self.assertNotEqual(current["numbered_f1_corners"], payload["turns_count"])
        self.assertIn("HISTORICAL_2021", payload["geometry_status"])

    def test_v420_imola_turn_handedness_matches_official_autodromo_map(self):
        payload = json.loads((ROOT / "V420" / "imola_official_turn_metadata_v420.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["turn_direction_source"]["publisher"],
                         "Autodromo Internazionale Enzo e Dino Ferrari")
        expected = [
            "RIGHT", "RIGHT", "RIGHT", "RIGHT", "LEFT", "RIGHT", "LEFT",
            "LEFT", "LEFT", "LEFT", "RIGHT", "RIGHT", "LEFT", "RIGHT",
            "LEFT", "LEFT", "RIGHT", "LEFT", "RIGHT", "RIGHT", "RIGHT",
        ]
        self.assertEqual([row["direction"] for row in payload["turns"]], expected)
        self.assertEqual(len(payload["turns"]), 21)


if __name__ == "__main__":
    unittest.main(verbosity=2)
