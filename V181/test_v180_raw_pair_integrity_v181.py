import json
import unittest
from pathlib import Path

REPORT = Path(__file__).with_name("v180_raw_pair_integrity_v181.json")

class V181RawPairIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))

    def test_scope_is_12_circuits_and_72_laps(self):
        self.assertEqual(self.data["scope"]["circuits"], 12)
        self.assertEqual(self.data["scope"]["laps"], 72)
        self.assertEqual(len(self.data["circuits"]), 12)
        self.assertTrue(all(c["laps"] == 6 for c in self.data["circuits"]))

    def test_stream_totals_match_inventory(self):
        self.assertEqual(self.data["totals"]["car_data_samples"], 21701)
        self.assertEqual(self.data["totals"]["gps_samples"], 22087)
        self.assertEqual(sum(c["car_data_samples"] for c in self.data["circuits"]), 21701)
        self.assertEqual(sum(c["gps_samples"] for c in self.data["circuits"]), 22087)

    def test_pair_integrity_gates(self):
        p = self.data["pair_integrity"]
        self.assertTrue(p["all_72_pairs_present"])
        self.assertTrue(p["all_driver_ids_match_folder"])
        self.assertTrue(p["all_timestamps_unique"])
        self.assertEqual(p["min_car_samples_per_lap"], 240)
        self.assertEqual(p["min_gps_samples_per_lap"], 253)
        self.assertGreaterEqual(p["min_car_sample_overlap_with_gps_pct"], 98.0)

    def test_no_geometry_or_driver_chrono_claims(self):
        self.assertIn("GPS-to-centreline geometric alignment", self.data["not_validated"])
        g = self.data["governance"]
        self.assertTrue(g["2024_drivers_are_measurement_samples_only"])
        self.assertTrue(g["no_game_pilot_scores_calculated"])
        self.assertTrue(g["no_coefficients_changed"])
        self.assertTrue(g["qualification_characteristic_not_started"])

if __name__ == "__main__":
    unittest.main()
