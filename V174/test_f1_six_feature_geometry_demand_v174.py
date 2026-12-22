import json
import unittest
from pathlib import Path

from V174.f1_six_feature_geometry_demand_v174 import audit_six_feature_geometry_manifest_v174

MANIFEST = Path(__file__).with_name("six_feature_geometry_manifest_v174.json")


class V174SixFeatureGeometryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.result = audit_six_feature_geometry_manifest_v174(cls.data)

    def test_exact_18_circuits_and_1455_portions(self):
        self.assertEqual(self.result["circuits"], 18)
        self.assertEqual(self.result["geometry_portions"], 1455)

    def test_six_global_volume_totals(self):
        self.assertAlmostEqual(self.result["feature_lengths_m"]["strong_braking_m"], 19612.726686, places=5)
        self.assertAlmostEqual(self.result["feature_lengths_m"]["medium_braking_m"], 21871.521662, places=5)
        self.assertAlmostEqual(self.result["feature_lengths_m"]["fast_corner_m"], 16888.618849, places=5)
        self.assertAlmostEqual(self.result["feature_lengths_m"]["slow_corner_m"], 11270.846875, places=5)
        self.assertAlmostEqual(self.result["feature_lengths_m"]["acceleration_out_corner_m"], 5485.367843, places=5)
        self.assertAlmostEqual(self.result["feature_lengths_m"]["acceleration_relaunch_m"], 7954.667625, places=5)

    def test_each_circuit_has_exclusive_distance_accounting(self):
        for c in self.data["circuits"]:
            assigned = sum(c["feature_lengths_m"].values())
            self.assertAlmostEqual(assigned + c["unassigned_length_m"], c["geometry_length_m"], delta=0.02)

    def test_provenance_and_quality_caveats_are_preserved(self):
        self.assertTrue(all(c["geometry_source"] and c["geometry_quality"] for c in self.data["circuits"]))
        self.assertIn("50m strong/medium split is provisional", " ".join(self.data["method"]["limitations"]))

    def test_no_game_scores_seconds_or_coefficients_are_fabricated(self):
        self.assertFalse(self.data["target_roster"]["six_game_driver_scores_available"])
        self.assertFalse(self.result["pilot_seconds_calculated"])
        self.assertFalse(self.result["coefficients_modified"])


if __name__ == "__main__":
    unittest.main()
