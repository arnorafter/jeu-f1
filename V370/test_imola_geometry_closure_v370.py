import unittest

from imola_geometry_closure_v370 import close_imola_geometry_v370


class V370Tests(unittest.TestCase):
    def fixtures(self):
        cross = {
            "official_gp": "Imola",
            "decision": "KEEP_V361_GEOMETRY_UNCHANGED_NO_INTERPOLATION",
            "lengths_m": {
                "fia_official_reference": 4909.0,
                "v361": 4907.09,
                "v361_minus_fia": -1.91,
            },
            "v361_longest_segment": {"index": 54, "length_m": 427.28},
            "osm_longest_segment": {
                "length_m": 402.663,
                "start_node_id": 58725903,
                "end_node_id": 2077556183,
                "entry_heading_delta_deg": 0.594,
                "exit_heading_delta_deg": 4.816,
            },
            "nearest_osm_distance_to_v361_segment_endpoints_m": [3.21, 0.57],
        }
        bassa = {
            "classification": "DETACHED_VARIANTE_BASSA_ALTERNATIVE_GEOMETRY_NOT_CURRENT_GP_LOOP",
            "ways": [{"way_id": wid} for wid in (176764793, 1025616646, 1025616647)],
            "total_length_m": 168.87,
            "bbox_lon_lat": {
                "west": 11.7163452, "south": 44.3437867,
                "east": 11.7181493, "north": 44.3440525,
            },
        }
        return cross, bassa

    def test_closes_imola_without_promoting_historical_variant(self):
        cross, bassa = self.fixtures()
        result = close_imola_geometry_v370(cross, bassa)
        self.assertEqual(result["audit_status"], "CLOSED_WITH_EXPLICIT_GEOMETRY_LIMITATIONS")
        self.assertTrue(result["long_segment_review"]["not_tamburello"])
        self.assertTrue(result["historical_variante_bassa"]["historical_anchor_inside_osm_bbox"])
        self.assertIn("DO_NOT_ADD_TO_ACTIVE_GP_LOOP", result["historical_variante_bassa"]["decision"])

    def test_rejects_wrong_gp(self):
        cross, bassa = self.fixtures()
        cross["official_gp"] = "Monza"
        with self.assertRaises(ValueError):
            close_imola_geometry_v370(cross, bassa)

    def test_rejects_changed_long_segment_measurement(self):
        cross, bassa = self.fixtures()
        cross["v361_longest_segment"]["length_m"] = 410.0
        with self.assertRaises(ValueError):
            close_imola_geometry_v370(cross, bassa)

    def test_rejects_missing_variante_bassa_way(self):
        cross, bassa = self.fixtures()
        bassa["ways"].pop()
        with self.assertRaises(ValueError):
            close_imola_geometry_v370(cross, bassa)

    def test_rejects_historical_anchor_outside_component(self):
        cross, bassa = self.fixtures()
        bassa["bbox_lon_lat"]["east"] = 11.717
        with self.assertRaises(ValueError):
            close_imola_geometry_v370(cross, bassa)


if __name__ == "__main__":
    unittest.main()
