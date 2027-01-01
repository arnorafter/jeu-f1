"""V431 — Imola OSM relation chain provenance and topology checks."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "V431" / "imola_osm_relation_provenance_v431.json"

class V431ImolaOSMChainTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA.read_text(encoding="utf-8"))

    def test_relation_identity_and_current_car_layout(self):
        src = self.data["source"]
        self.assertEqual(self.data["layout_id"], "imola-gp")
        self.assertEqual(src["relation_id"], 9291096)
        self.assertEqual(src["relation_version"], 6)
        self.assertEqual(src["traversal_direction"], "counterclockwise")
        self.assertEqual(src["official_length_m"], 4909)
        self.assertAlmostEqual(src["geometry_length_m"], 4904.5, places=1)
        self.assertEqual(src["license"], "ODbL 1.0")

    def test_ordered_way_chain_has_exact_shared_node_joins_and_closes(self):
        ways = self.data["ordered_way_chain"]
        self.assertEqual(len(ways), 32)
        for way in ways:
            self.assertFalse(way["reversed"])
            self.assertNotEqual(way["start_node_id"], way["end_node_id"])
        for left, right in zip(ways, ways[1:]):
            self.assertEqual(left["end_node_id"], right["start_node_id"])
        self.assertEqual(ways[-1]["end_node_id"], ways[0]["start_node_id"])
        self.assertEqual(ways[0]["start_node_id"], 4797338707)

    def test_motorcycle_bypass_and_pit_lane_are_not_course_segments(self):
        excluded = {item["id"]: item["reason"] for item in self.data["excluded_members"]}
        self.assertIn("motorcycle Variante Bassa bypass", excluded[176764793])
        self.assertIn("motorcycle Variante Bassa bypass", excluded[1025616646])
        self.assertIn("motorcycle Variante Bassa bypass", excluded[1025616647])
        self.assertIn("pit lane", excluded[196368195])

    def test_scope_is_topological_provenance_only(self):
        validation = self.data["validation"]
        self.assertEqual(validation["full_shape_alignment_to_v361"], "NOT_COMPUTED")
        self.assertEqual(validation["fia_corner_stationing"], "NOT_LOCALIZED")
        self.assertEqual(validation["local_widths"], "NOT_PROVIDED")
        self.assertFalse(validation["production_duel_certification"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
