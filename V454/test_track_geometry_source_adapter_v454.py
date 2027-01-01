from __future__ import annotations

import unittest

from V393.track_frame_duel_geometry_v393 import TrackGeometryV393
from V454.track_geometry_source_adapter_v454 import load_track_geometry_v454


class TrackGeometrySourceAdapterV454Tests(unittest.TestCase):
    def test_loads_monza_with_explicit_track_widths(self):
        geometry, metadata = load_track_geometry_v454("Monza")
        self.assertIsInstance(geometry, TrackGeometryV393)
        self.assertEqual(metadata["quality_status"], "accepted_for_pilot")
        self.assertTrue(metadata["track_widths_explicit"])
        self.assertGreater(metadata["point_count"], 1000)
        self.assertTrue(all(p.width_left_m > 0 and p.width_right_m > 0
                            for p in geometry.points))

    def test_loads_united_states_with_explicit_track_widths(self):
        geometry, metadata = load_track_geometry_v454("États-Unis")
        self.assertEqual(metadata["quality_status"], "accepted_for_pilot")
        self.assertEqual(len(geometry.points), metadata["point_count"])

    def test_rejects_unreviewed_circuit(self):
        with self.assertRaisesRegex(ValueError, "not_audited"):
            load_track_geometry_v454("Canada")

    def test_rejects_known_geometry_mismatch(self):
        with self.assertRaisesRegex(ValueError, "rejected_geometry_mismatch"):
            load_track_geometry_v454("Abu Dhabi")

    def test_rejects_pending_hockenheim_promotion(self):
        with self.assertRaisesRegex(ValueError, "candidate_duel_geometry_passed_pending_runtime_validation"):
            load_track_geometry_v454("Hockenheim")


if __name__ == "__main__":
    unittest.main()
