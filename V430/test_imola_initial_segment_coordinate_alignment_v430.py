"""V430 — local WGS84 alignment sample for Imola; fail closed beyond scope."""
import json
import math
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "V430" / "imola_initial_segment_coordinate_alignment_v430.json"

def haversine_m(a, b):
    lon1, lat1 = map(math.radians, a)
    lon2, lat2 = map(math.radians, b)
    dlon, dlat = lon2 - lon1, lat2 - lat1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * 6371000 * math.asin(math.sqrt(h))

class V430ImolaLocalAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA.read_text(encoding="utf-8"))

    def test_eight_ordered_anchor_distances_are_reproducible(self):
        rows = self.data["anchors"]
        self.assertEqual(len(rows), 8)
        distances = []
        for expected_index, row in enumerate(rows):
            self.assertEqual(row["index"], expected_index)
            measured = haversine_m(row["v361"], row["atlas"])
            self.assertAlmostEqual(measured, row["distance_m"], delta=0.02)
            distances.append(measured)
        self.assertLess(max(distances), 10.0)
        self.assertAlmostEqual(sum(distances) / len(distances), 4.62375, delta=0.02)

    def test_order_and_finish_anchor_are_preserved(self):
        rows = self.data["anchors"]
        self.assertTrue(all(rows[i]["v361"][0] > rows[i+1]["v361"][0] for i in range(7)))
        self.assertEqual(rows[0]["role"], "finish marker anchor")
        self.assertAlmostEqual(haversine_m(rows[0]["v361"], rows[0]["atlas"]), 1.43, delta=0.02)

    def test_audit_does_not_claim_whole_lap_or_duel_certification(self):
        result = self.data["results"]
        self.assertEqual(result["status"], "LOCAL_INITIAL_SEGMENT_CORRESPONDENCE_PASS_WHOLE_LAP_NOT_VALIDATED")
        self.assertFalse(self.data["sources"]["v361"]["source_points"] == 8)
        joined = " ".join(self.data["limits"]).lower()
        self.assertIn("remaining lap is not validated", joined)
        self.assertIn("no left/right track-edge profile", joined)
        self.assertIn("no lateral room", joined)

if __name__ == "__main__":
    unittest.main(verbosity=2)
