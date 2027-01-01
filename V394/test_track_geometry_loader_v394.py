"""V394 tests for real, pinned circuit geometry and fail-closed quality gates."""
import unittest

from V394.track_geometry_loader_v394 import (
    list_track_geometry_quality_v394, load_track_geometry_v394,
)


class V394Tests(unittest.TestCase):
    def test_only_pilot_accepted_tracks_load_by_default(self):
        for name in ("États-Unis", "Monza"):
            loaded = load_track_geometry_v394(name)
            self.assertEqual(loaded.quality_status, "accepted_for_pilot")
            self.assertGreater(len(loaded.geometry.points), 100)
            self.assertEqual(len(loaded.width_right_m_by_point), len(loaded.geometry.points))
            self.assertEqual(len(loaded.width_left_m_by_point), len(loaded.geometry.points))

    def test_unaudited_geometry_requires_research_opt_in(self):
        with self.assertRaises(ValueError):
            load_track_geometry_v394("Canada")
        loaded = load_track_geometry_v394("Canada", allow_unvalidated=True)
        self.assertEqual(loaded.quality_status, "not_audited")

    def test_rejected_and_missing_layouts_remain_blocked(self):
        with self.assertRaises(ValueError):
            load_track_geometry_v394("Abu Dhabi", allow_unvalidated=True)
        with self.assertRaises(ValueError):
            load_track_geometry_v394("Imola", allow_unvalidated=True)

    def test_inventory_exposes_every_circuit_and_quality(self):
        rows = list_track_geometry_quality_v394()
        self.assertEqual(len(rows), 18)
        statuses = {row["circuit_name"]: row["quality_status"] for row in rows}
        self.assertEqual(statuses["États-Unis"], "accepted_for_pilot")
        self.assertEqual(statuses["Monza"], "accepted_for_pilot")
        self.assertEqual(statuses["Abu Dhabi"], "rejected_geometry_mismatch")
        self.assertEqual(statuses["Imola"], "missing")


if __name__ == "__main__":
    unittest.main()
