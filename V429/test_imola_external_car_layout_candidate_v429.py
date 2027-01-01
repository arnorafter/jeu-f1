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
        self.assertEqual(src["osm_route_relation_id"], 9291096)
        self.assertEqual(src["osm_route_relation_version"], 6)
        self.assertEqual(src["pit_lane_way_id"], 196368195)
        self.assertEqual(src["geometry_license"], "ODbL 1.0 (derived OSM geometry)")

    def test_global_length_is_only_a_sanity_check(self):
        lengths = self.data["lengths"]
        self.assertAlmostEqual(lengths["candidate_geometry_m"], 4904.5, places=1)
        self.assertAlmostEqual(lengths["official_fia_2025_m"], 4909, places=1)
        self.assertLess(abs(lengths["candidate_delta_percent"]), 0.1)
        self.assertEqual(self.data["comparison"]["geometry_alignment_to_v361"], "NOT_COMPUTED")
        self.assertEqual(self.data["comparison"]["corner_stations"], "NOT_LOCALIZED")

    def test_initial_segment_has_a_local_wgs84_correspondence_only(self):
        value = self.data["comparison"]["v361_initial_route_sample"]
        self.assertIn("1.03–8.91 m", value)
        self.assertAlmostEqual(self.data["comparison"]["v361_source_first_point_to_atlas_finish_marker_m"], 1.43, places=2)
        self.assertIn("not a whole-lap shape fit", value)

    def test_no_lateral_or_production_certification_is_claimed(self):
        self.assertEqual(self.data["comparison"]["left_right_edge_profiles"], "NOT_PROVIDED_IN_THIS_DATASET_EXCERPT")
        joined = " ".join(self.data["limits"]).lower()
        self.assertIn("no station-by-station left/right track-edge profile", joined)
        self.assertIn("production duels", joined)
        self.assertEqual(self.data["comparison"]["status"],
                         "EXTERNAL_CURRENT_CAR_LAYOUT_CANDIDATE_NOT_YET_ALIGNED_OR_CERTIFIED")

if __name__ == "__main__":
    unittest.main(verbosity=2)
