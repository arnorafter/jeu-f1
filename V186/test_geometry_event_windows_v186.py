import unittest
import numpy as np
from V186.geometry_event_windows_v186 import (
    post_corner_zone_masks, portion_labels_at_s, post_corner_split_boundaries,
)

class GeometryEventWindowTests(unittest.TestCase):
    def setUp(self):
        self.portions = [
            {"start_m": 0, "length_m": 100, "type": "Ligne droite", "radius_median_m": 999},
            {"start_m": 100, "length_m": 20, "type": "Virage lent", "radius_median_m": 50},
            {"start_m": 120, "length_m": 280, "type": "Ligne droite", "radius_median_m": 999},
            {"start_m": 400, "length_m": 30, "type": "Virage moyen", "radius_median_m": 150},
            {"start_m": 430, "length_m": 270, "type": "Ligne droite", "radius_median_m": 999},
            {"start_m": 700, "length_m": 20, "type": "Virage lent", "radius_median_m": 60},
            {"start_m": 720, "length_m": 180, "type": "Ligne droite", "radius_median_m": 999},
            {"start_m": 900, "length_m": 20, "type": "Virage moyen", "radius_median_m": 100},
            {"start_m": 920, "length_m": 80, "type": "Ligne droite", "radius_median_m": 999},
        ]

    def test_windows_are_circular_and_use_the_correct_previous_anchor(self):
        x = post_corner_zone_masks([150, 500, 740, 950, 50], self.portions, 1000)
        self.assertEqual(x["acceleration_out_candidate"].tolist(), [True, False, True, True, False])
        self.assertEqual(x["acceleration_relaunch_candidate"].tolist(), [False, True, False, True, False])
        self.assertEqual(x["overlap_candidate"].tolist(), [False, False, False, True, False])

    def test_overlapping_candidates_are_preserved_not_arbitrated(self):
        portions = [
            {"start_m": 0, "length_m": 100, "type": "Ligne droite", "radius_median_m": 999},
            {"start_m": 100, "length_m": 20, "type": "Virage lent", "radius_median_m": 50},
            {"start_m": 120, "length_m": 10, "type": "Virage moyen", "radius_median_m": 150},
            {"start_m": 130, "length_m": 870, "type": "Ligne droite", "radius_median_m": 999},
        ]
        x = post_corner_zone_masks([180], portions, 1000)
        self.assertTrue(x["acceleration_out_candidate"][0])
        self.assertTrue(x["acceleration_relaunch_candidate"][0])
        self.assertTrue(x["overlap_candidate"][0])

    def test_geometry_labels_and_split_boundaries(self):
        labels = portion_labels_at_s([110, 200, 410, 710], self.portions, 1000)
        self.assertEqual(labels.tolist(), ["slow_corner", "other", "other", "slow_corner"])
        boundaries = post_corner_split_boundaries(self.portions, 1000)
        self.assertIn(370.0, boundaries.tolist())
        self.assertIn(550.0, boundaries.tolist())

    def test_rejects_non_contiguous_geometry(self):
        broken = [dict(x) for x in self.portions]
        broken[2]["start_m"] += 5
        with self.assertRaisesRegex(ValueError, "gap or overlap"):
            post_corner_zone_masks([150], broken, 1000)

if __name__ == "__main__":
    unittest.main()
