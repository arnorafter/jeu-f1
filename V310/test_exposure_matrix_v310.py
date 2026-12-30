import json
import unittest
from pathlib import Path
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS

DATA = Path(__file__).with_name("18_circuit_exposure_matrix_v310.json")

class ExposureMatrixV310Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads(DATA.read_text(encoding="utf-8"))
        cls.rows = {x["official_gp"]: x for x in cls.report["circuits"]}

    def test_exact_official_18_circuit_calendar_covered_once(self):
        self.assertEqual(self.report["official_circuit_count"], 18)
        self.assertEqual(self.report["covered_circuit_count"], 18)
        self.assertEqual(self.report["missing_official_circuits"], [])
        self.assertEqual([x["official_gp"] for x in self.report["circuits"]], list(OFFICIAL_GPS))
        self.assertEqual(len(self.rows), 18)

    def test_all_six_exposure_features_present_and_nonnegative(self):
        self.assertEqual(set(self.report["feature_mapping"]), {"FP", "FM", "VR", "VL", "AP", "AM"})
        for gp, row in self.rows.items():
            with self.subTest(gp=gp):
                self.assertGreaterEqual(row["median_coverage_pct"], 65.0)
                self.assertGreater(row["laps"], 0)
                self.assertGreater(row["drivers"], 0)
                self.assertEqual(set(row["features"]), {"FP", "FM", "VR", "VL", "AP", "AM"})
                for feature in row["features"].values():
                    self.assertGreaterEqual(feature["events_per_lap"], 0)
                    self.assertGreaterEqual(feature["distance_m_per_lap"], 0)

    def test_all_sources_reconcile_to_11_plus_5_plus_2(self):
        self.assertEqual(self.report["source_version_counts"], {"V174": 11, "V309": 5, "V308": 2})
        self.assertEqual(self.rows["Hockenheim"]["source_year"], 2019)
        self.assertEqual(self.rows["Nürburgring"]["source_year"], 2020)
        self.assertEqual(self.rows["Brazil"]["wet_laps_excluded"], 197)
        self.assertEqual(self.rows["Hockenheim"]["source_specific_sampling_adapter"]["coordinate_path_rejected_lap_count"], 6)

    def test_weather_and_ap_caveats_are_preserved(self):
        self.assertEqual(self.rows["Bahreïn"]["weather_status"], "weather_unverified")
        self.assertEqual(self.rows["Belgique"]["weather_status"], "mixed_weather_not_filterable")
        self.assertEqual(self.rows["Nürburgring"]["features"]["AP"]["events_per_lap"], 0.0)
        self.assertTrue(any("AP/AM" in x for x in self.report["limitations"]))

    def test_no_production_calibration_or_seconds_are_applied(self):
        self.assertFalse(self.report["pilot_circuit_chrono_matrix_reproduced"])
        self.assertFalse(self.report["v2_0_199_seconds_per_gp_reproduced"])
        self.assertFalse(self.report["production_coefficients_changed"])
        self.assertFalse(self.report["pilot_seconds_calculated"])
        self.assertFalse(self.report["game_driver_scores_used"])

if __name__ == "__main__":
    unittest.main()
