"""V435 — Imola OSM mapped barriers/runoff inventory; proximity is not track-edge certification."""
import json
import unittest
from pathlib import Path

DATA = Path(__file__).resolve().parent / "imola_mapped_barriers_runoff_v435.geojson"

class V435ImolaMappedEnvironmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(DATA.read_text(encoding="utf-8"))

    def test_source_and_license_are_pinned(self):
        src = self.doc["source"]
        self.assertEqual(src["repository"], "tobi/track-atlas")
        self.assertEqual(src["commit"], "2d396b7b67c3195f4bf2c663615e3b134e0d651a")
        self.assertEqual(src["license"], "ODbL 1.0")
        self.assertIn("OpenStreetMap contributors", src["attribution"])

    def test_inventory_contains_only_mapped_barriers_and_runoff(self):
        features = self.doc["features"]
        self.assertEqual(len(features), 164)
        self.assertEqual(sum(f["properties"]["class"] == "barrier" for f in features), 150)
        self.assertEqual(sum(f["properties"]["class"] == "runoff" for f in features), 14)
        self.assertTrue(all(f["properties"]["class"] in {"barrier", "runoff"} for f in features))

    def test_proximity_metrics_are_reproducibly_recorded(self):
        summary = self.doc["summary"]
        self.assertEqual(summary["barriers_within_10m"], 10)
        self.assertEqual(summary["barriers_within_20m"], 78)
        self.assertEqual(summary["runoff_within_10m"], 12)
        self.assertEqual(summary["runoff_within_20m"], 14)
        self.assertAlmostEqual(summary["nearest_barrier_m"], 6.84, delta=0.01)
        self.assertAlmostEqual(summary["nearest_runoff_m"], 6.718, delta=0.01)

    def test_inventory_is_not_misrepresented_as_track_edges(self):
        limits = " ".join(self.doc["limits"]).lower()
        self.assertIn("not necessarily circuit edge limits", limits)
        self.assertIn("do not form a complete continuous track boundary", limits)
        self.assertIn("no left/right track-edge profile", limits)
        self.assertIn("not certified", limits)

if __name__ == "__main__":
    unittest.main(verbosity=2)
