"""V429 — external current-layout Imola candidate audit, fail-closed."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "V429" / "imola_external_car_layout_candidate_v429.json"

class V429ImolaExternalCandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(AUDIT.read_text(encoding="utf-8"))

    def test_candidate_is_explicitly_current_car_gp_layout(self):
        src = self.data["source"]
        self.assertEqual(src["layout_id"], "imola-gp")
        self.assertEqual(src["label"], "Grand Prix circuit · cars")
        self.assertEqual(src["upstream_osm_relation_id"], 9291096)
        self.assertEqual(src["geometry_license"], "ODbL 1.0 (derived OSM geometry)")

    def test_global_length_is_only_a_sanity_check(self):
        lengths = self.data["lengths"]
        self.assertAlmostEqual(lengths["candidate_geometry_m"], 4904.5, places=1)
        self.assertAlmostEqual(lengths["official_fia_2025_m"], 4909, places=1)
        self.assertLess(abs(lengths["candidate_delta_percent"]), 0.1)
        self.assertEqual(self.data["comparison"]["geometry_alignment_to_v361"], "NOT_COMPUTED")
        self.assertEqual(self.data["comparison"]["corner_stations"], "NOT_LOCALIZED")

    def test_motorcycle_bypass_and_pit_lane_are_not_mixed_into_car_layout(self):
        src = self.data["source"]
        self.assertIn(176764793, src["excluded_motorcycle_bypass_member_ids"])
        self.assertIn(1025616646, src["excluded_motorcycle_bypass_member_ids"])
        self.assertIn(1025616647, src["excluded_motorcycle_bypass_member_ids"])
        self.assertNotEqual(src["known_pit_lane_way_id"], src["known_raceway_member_way_id"])

    def test_no_lateral_or_production_certification_is_claimed(self):
        self.assertEqual(self.data["comparison"]["left_right_edge_profiles"], "NOT_PROVIDED_IN_THIS_DATASET_EXCERPT")
        joined = " ".join(self.data["limits"]).lower()
        self.assertIn("no station-by-station left/right track-edge profile", joined)
        self.assertIn("production duels", joined)
        self.assertEqual(self.data["comparison"]["status"],
                         "EXTERNAL_CURRENT_CAR_LAYOUT_CANDIDATE_NOT_YET_ALIGNED_OR_CERTIFIED")

if __name__ == "__main__":
    unittest.main(verbosity=2)
