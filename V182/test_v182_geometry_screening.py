import json
import unittest
from pathlib import Path
REPORT = Path(__file__).with_name("v182_geometry_screening.json")
class V182Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
    def test_scope(self):
        self.assertEqual(self.data["totals"]["circuits"], 12)
        self.assertEqual(self.data["totals"]["laps"], 72)
        self.assertTrue(all(c["laps"] == 6 for c in self.data["circuits"]))
    def test_scale(self):
        ratios = [c["median_raw_path_ratio"] for c in self.data["circuits"]]
        self.assertGreater(min(ratios), 9.7)
        self.assertLess(max(ratios), 10.0)
        self.assertEqual(self.data["method"]["coordinate_divisor"], 10)
    def test_review_gate(self):
        review = {c["name"] for c in self.data["circuits"] if c["status"] == "REVIEW_LAYOUT_OR_ALIGNMENT"}
        self.assertEqual(review, {"Australia", "Barcelona", "Zandvoort", "China"})
    def test_governance(self):
        g = self.data["governance"]
        self.assertTrue(g["2024_drivers_are_measurement_samples_only"])
        self.assertFalse(g["game_driver_scores_used"])
        self.assertFalse(g["pilot_seconds_calculated"])
        self.assertFalse(g["coefficients_modified"])
        self.assertFalse(g["qualification_characteristic_started"])
if __name__ == "__main__":
    unittest.main()
