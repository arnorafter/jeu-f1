import json
import unittest
from pathlib import Path

DATA = Path(__file__).with_name("historical_german_exposures_v308.json")

class GermanTelemetryRecoveryV308Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not DATA.exists():
            raise RuntimeError("Run recover_german_telemetry_v308.py before this test")
        cls.report = json.loads(DATA.read_text(encoding="utf-8"))
        cls.by_gp = {row["official_gp"]: row for row in cls.report["circuits"]}

    def test_exact_two_previously_missing_german_gps_are_recovered(self):
        self.assertEqual(self.report["version"], "V308")
        self.assertEqual(set(self.by_gp), {"Hockenheim", "Nürburgring"})
        self.assertEqual(self.report["unresolved_official_gps"], [])

    def test_historical_source_commits_are_pinned(self):
        self.assertEqual(self.report["source_commits"]["2019"], "71871ce0e4c1d24489a328a568f11ce3b8d386bb")
        self.assertEqual(self.report["source_commits"]["2020"], "3b0db1211fbd7dbadc87a8c680a2ac070a02224a")
        self.assertEqual(self.report["source_file_count"], len(self.report["source_files"]))
        self.assertEqual(self.report["source_file_count"], 163)
        paths = [item["path"] for item in self.report["source_files"]]
        self.assertEqual(len(paths), len(set(paths)))
        self.assertTrue(all(len(item["sha256"]) == 64 for item in self.report["source_files"]))

    def test_both_circuits_pass_coverage_and_raw_stream_quality(self):
        for gp, row in self.by_gp.items():
            with self.subTest(gp=gp):
                self.assertEqual(row["status"], "diagnostic_extraction")
                self.assertGreaterEqual(row["drivers"], 18)
                self.assertGreaterEqual(row["laps"], 30)
                self.assertGreaterEqual(row["selected_laps_count"], row["laps"])
                self.assertEqual(row["selected_laps_rejected_by_65pct_distance_gate"], row["selected_laps_count"] - row["laps"])
                self.assertGreaterEqual(row["median_coverage_pct"], 65.0)
                quality = row["quality_gate_v181"]
                self.assertEqual(quality["valid_laps"], quality["selected_laps_checked"])
                self.assertGreaterEqual(quality["min_car_samples"], 200)
                self.assertGreaterEqual(quality["min_gps_samples"], 200)
                self.assertGreaterEqual(quality["min_car_coverage_pct"], 94.0)
                self.assertGreaterEqual(quality["min_gps_coverage_pct"], 94.0)
                self.assertEqual(row["double_count_check"], "PASS")
                self.assertTrue(all(0.95 <= lap["coordinate_path_ratio"] <= 1.05 for lap in row["selected_laps"]))

    def test_incomplete_coordinate_traces_are_rejected_and_replaced(self):
        hockenheim = self.by_gp["Hockenheim"]
        rejected = hockenheim["coordinate_path_rejected_laps"]
        self.assertEqual(len(rejected), 6)
        self.assertTrue({"RIC", "ALB", "KUB", "MAG", "KVY", "LEC"}.issubset({x["driver_code"] for x in rejected}))
        self.assertEqual(hockenheim["selected_laps_count"], hockenheim["laps"])

    def test_weather_midpoints_are_matched_and_selected_laps_are_dry(self):
        for row in self.by_gp.values():
            self.assertEqual(row["weather_audit"]["weather_unmatched_laps_excluded"], 0)
            self.assertGreaterEqual(row["weather_audit"]["dry_laps_weather_matched"], row["laps"])
            self.assertEqual(row["weather_audit"]["selected_dry_laps"], len(row["selected_laps"]))

    def test_sampling_adapter_is_explicit_and_production_is_untouched(self):
        self.assertEqual(self.report["method"]["event_definitions"], "V174 six exclusive feature definitions and thresholds unchanged")
        for row in self.by_gp.values():
            self.assertEqual(row["sampling_adapter"]["minimum_sample_interval_s"], 0.05)
            self.assertTrue(any(x["min_sample_interval_s"] < 0.15 for x in row["selected_laps"]))
            self.assertEqual(row["sampling_adapter"]["maximum_sample_interval_s"], 0.40)
            self.assertFalse(row["sampling_adapter"]["additional_interpolation"])
        self.assertFalse(self.report["production_coefficients_changed"])
        self.assertFalse(self.report["pilot_seconds_calculated"])
        self.assertFalse(self.report["game_driver_scores_used"])

if __name__ == "__main__":
    unittest.main()
