import json
import unittest
from pathlib import Path

DATA = Path(__file__).with_name("missing_circuit_recovery_v398.json")


class TestMissingCircuitRecoveryV398(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA.read_text(encoding="utf-8"))
        cls.by_gp = {row["circuit"]: row for row in cls.data["circuits"]}

    def test_exactly_the_five_blocked_circuits_are_covered(self):
        self.assertEqual(set(self.by_gp), {
            "Abu Dhabi", "Imola", "Zandvoort", "Hockenheim", "Nürburgring",
        })

    def test_abu_dhabi_six_laps_agree_but_length_remains_conditional(self):
        row = self.by_gp["Abu Dhabi"]
        self.assertEqual(row["dry_laps_selected"], 6)
        self.assertLess(row["cross_lap_max_rmse_m_excluding_reference"], 10)
        self.assertGreaterEqual(row["cross_lap_min_coverage_pct_excluding_reference"], 95)
        self.assertGreaterEqual(row["cross_lap_min_direction_pct_excluding_reference"], 95)
        self.assertGreater(abs(row["length_delta_pct"]), 1)
        self.assertLess(abs(row["length_delta_pct"]), 2)
        self.assertEqual(row["status"], "candidate_telemetry_consistent_conditional_length")

    def test_imola_six_laps_agree_but_widths_are_missing(self):
        row = self.by_gp["Imola"]
        self.assertEqual(row["dry_laps_selected"], 6)
        self.assertLess(row["cross_lap_max_rmse_m_excluding_reference"], 10)
        self.assertGreaterEqual(row["cross_lap_min_coverage_pct_excluding_reference"], 95)
        self.assertGreaterEqual(row["cross_lap_min_direction_pct_excluding_reference"], 95)
        self.assertLessEqual(abs(row["length_delta_pct"]), 1)
        self.assertEqual(row["track_widths"], "missing")
        self.assertEqual(row["status"], "candidate_telemetry_consistent_widths_missing")

    def test_zandvoort_external_telemetry_is_available_and_dry_weather_is_documented(self):
        row = self.by_gp["Zandvoort"]
        self.assertEqual(row["external_position_feed"], "available_in_F1Archive")
        self.assertEqual(row["external_samples_per_driver"], 35731)
        self.assertEqual(row["weather_rainfall_nonzero_observations"], 0)

    def test_hockenheim_and_nurburgring_historical_telemetry_is_found(self):
        h = self.by_gp["Hockenheim"]
        n = self.by_gp["Nürburgring"]
        self.assertEqual(h["external_position_feed"], "available_in_F1Archive")
        self.assertEqual(n["external_position_feed"], "available_in_F1Archive")
        self.assertEqual(h["external_samples_per_driver"], 35072)
        self.assertEqual(n["external_samples_per_driver"], 37283)
        self.assertEqual(h["geometry_source"], "TUMFTM V361; 914 centreline points and left/right width profile")
        self.assertEqual(n["geometry_source"], "TUMFTM V361; 1,029 centreline points and left/right width profile")

    def test_no_raw_third_party_coordinates_or_production_promotion(self):
        governance = self.data["governance"]
        self.assertFalse(governance["raw_third_party_telemetry_committed"])
        self.assertFalse(governance["telemetry_derived_raw_coordinates_committed"])
        self.assertFalse(governance["production_geometry_promoted"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
