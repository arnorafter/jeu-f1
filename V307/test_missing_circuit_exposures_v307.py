import json
import unittest
from pathlib import Path

DATA = Path(__file__).with_name("missing_circuit_exposures_v307.json")

class MissingCircuitExposuresV307Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads(DATA.read_text(encoding="utf-8"))
        cls.by_gp = {row["official_gp"]: row for row in cls.report["circuits"]}

    def test_exact_five_previously_missing_2024_circuits_recovered(self):
        self.assertEqual(self.report["version"], "V307")
        self.assertEqual(set(self.by_gp), {"Mexico", "Brazil", "Australia", "Zandvoort", "Chine"})
        self.assertEqual(self.report["circuit_count"], 5)

    def test_each_circuit_has_reconciled_weather_and_valid_v174_exposure(self):
        for gp, row in self.by_gp.items():
            with self.subTest(gp=gp):
                self.assertEqual(row["status"], "diagnostic_extraction")
                self.assertGreaterEqual(row["median_coverage_pct"], 65.0)
                self.assertEqual(row["double_count_check"], "PASS")
                self.assertEqual(row["weather_audit"]["weather_unmatched_laps_excluded"], 0)
                self.assertEqual(row["laps"], row["weather_audit"]["dry_laps_available_after_two_per_driver_cap"])
                self.assertEqual(row["source_session"]["session_name"], "Qualifying")
                self.assertEqual(row["source_session"]["session_key"], row["source_session"]["weather_session_key"])
                self.assertEqual(row["quality_gate_v181"]["valid_laps"], row["quality_gate_v181"]["selected_laps_checked"])
                self.assertGreaterEqual(row["quality_gate_v181"]["min_car_data_samples"], 200)
                self.assertGreaterEqual(row["quality_gate_v181"]["min_location_samples"], 200)
                self.assertGreaterEqual(row["quality_gate_v181"]["min_car_data_coverage_pct"], 94.0)
                self.assertGreaterEqual(row["quality_gate_v181"]["min_location_coverage_pct"], 94.0)

    def test_brazil_wet_laps_are_excluded_not_mixed_into_dry_baseline(self):
        brazil = self.by_gp["Brazil"]
        self.assertEqual(brazil["weather_audit"]["wet_laps_excluded"], 197)
        self.assertEqual(brazil["weather_audit"]["dry_laps_available_after_two_per_driver_cap"], 34)
        self.assertEqual(brazil["laps"], 34)
        self.assertIn("wet laps excluded", brazil["weather_interpretation"])
        self.assertEqual(brazil["weather_audit"]["sector_complete_non_pit_laps_before_weather"], 250)
        self.assertEqual(brazil["weather_audit"]["dry_laps_weather_matched"], 53)

    def test_source_hashes_and_no_production_calibration(self):
        self.assertEqual(self.report["sources"]["telemetry_sha256"], "75838d7300ce70f2d9df8c7f91f81635db43925b489dc131535e4e2acfff94de")
        self.assertEqual(self.report["sources"]["weather_sha256"], "cf65f98ae2b3612ab066eace5baac57573531b94406449a5737bcf3a2f9a5d10")
        self.assertFalse(self.report["production_coefficients_changed"])
        self.assertFalse(self.report["pilot_seconds_calculated"])
        self.assertFalse(self.report["game_driver_scores_used"])
        self.assertEqual(set(self.report["unresolved_official_gps"]), {"Allemagne — Hockenheim", "Allemagne — Nürburgring"})

if __name__ == "__main__":
    unittest.main()
