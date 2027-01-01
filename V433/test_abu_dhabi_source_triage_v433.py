"""V433 — Abu Dhabi source triage and turn-marker crosswalk.

The CHQ-derived candidate is quarantined: permission is unverified and its
centreline does not geometrically corroborate V432. The licensed Track Atlas
turn fractions are used only to label the already-tested synthetic windows.
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "V433" / "abu_dhabi_source_triage_v433.json"


class V433AbuDhabiSourceTriageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA.read_text(encoding="utf-8"))

    def test_chq_asset_is_quarantined_not_importable(self):
        src = self.data["quarantined_width_candidate"]
        self.assertFalse(src["import_permitted"])
        self.assertIn("PERMISSION_UNVERIFIED", src["reason_codes"])
        self.assertIn("CENTRELINE_SHAPE_NOT_CORROBORATED", src["reason_codes"])
        self.assertIn("TURN_METADATA_COUNT_MISMATCH", src["reason_codes"])
        self.assertIn("Permission unverified", src["stated_permission"])
        self.assertEqual(src["source_metrics"]["sample_count"], 1054)
        self.assertEqual(src["source_metrics"]["reported_turn_metadata_count"], 14)
        self.assertEqual(src["source_metrics"]["left_boundary_points"], 528)
        self.assertEqual(src["source_metrics"]["right_boundary_points"], 528)
        self.assertTrue(src["semantic_caution"]["no_values_imported"])

    def test_similar_length_does_not_override_bad_shape_fit(self):
        fit = self.data["quarantined_width_candidate"]["shape_comparison_to_v432_osm"]
        self.assertAlmostEqual(fit["rms_m"], 187.72, delta=0.1)
        self.assertGreater(fit["rms_m"], 50.0)
        self.assertFalse(fit["acceptable"])
        self.assertAlmostEqual(
            self.data["quarantined_width_candidate"]["source_metrics"]["length_m"],
            5277.87, delta=0.01,
        )
        self.assertAlmostEqual(
            self.data["quarantined_width_candidate"]["source_metrics"]["length_error_vs_fia_pct"],
            -0.0593, delta=0.001,
        )

    def test_wall_offsets_are_not_mislabelled_as_road_edges(self):
        caution = self.data["quarantined_width_candidate"]["semantic_caution"]
        self.assertIn("not road-edge offsets", caution["wL_wR_are"])
        self.assertIn("not independently surveyed", caution["boundary_left_right_are"])
        self.assertTrue(caution["no_values_imported"])

    def test_licensed_blender_geometry_is_a_lead_not_an_import(self):
        lead = self.data["licensed_geometry_lead"]
        self.assertEqual(lead["license"], "CC BY-SA 4.0")
        self.assertEqual(lead["source_credit"], "AdityaJainDXB")
        self.assertIn("Road", lead["expected_mesh_categories"])
        self.assertIn("Kerb", lead["expected_mesh_categories"])
        self.assertFalse(lead["accessible_mesh_in_git"])
        self.assertIn("Obtain the exact licensed GLB", lead["next_action"])

    def test_v432_windows_crosswalk_to_t7_and_t16_only_approximately(self):
        rows = self.data["turn_marker_crosswalk"]["window_crosswalk"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["nearest_turn"], "T7")
        self.assertEqual(rows[1]["nearest_turn"], "T16")
        self.assertLessEqual(rows[0]["distance_to_marker_m"], 3.0)
        self.assertLessEqual(rows[1]["distance_to_marker_m"], 30.0)
        self.assertIn("not survey-grade", self.data["turn_marker_crosswalk"]["source_note"])
        self.assertIn("Do not replace FIA apex", self.data["turn_marker_crosswalk"]["restriction"])

    def test_track_edge_and_production_status_remain_fail_closed(self):
        status = self.data["status"]
        self.assertEqual(status["road_edge_profile"], "UNKNOWN")
        self.assertFalse(status["track_limits_certification"])
        self.assertFalse(status["production_integration"])
        self.assertEqual(status["global_progress_pct"], 87)


if __name__ == "__main__":
    unittest.main(verbosity=2)
