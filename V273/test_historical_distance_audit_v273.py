import json
import tempfile
import unittest
from pathlib import Path

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V273.historical_distance_audit_v273 import build_historical_distance_audit_v273


class HistoricalDistanceAuditV273Tests(unittest.TestCase):
    def test_audits_all_18_gps_and_keeps_game_distance_unassigned(self):
        report = build_historical_distance_audit_v273()
        self.assertEqual(report["version"], "V273")
        self.assertEqual(report["grand_prix_count"], 18)
        self.assertEqual(report["historical_reference_count"], 16)
        self.assertEqual(report["missing_historical_reference_count"], 2)
        self.assertEqual(tuple(row["gp"] for row in report["rows"]), OFFICIAL_GPS)
        self.assertFalse(report["game_policy_changed"])
        self.assertFalse(report["race_simulation_started"])
        for row in report["rows"]:
            self.assertIsNone(row["game_race_laps"])
            self.assertIsNone(row["game_race_distance_km"])
            if row["historical_race_sessions"]:
                self.assertGreater(row["observed_race_laps_median"], 0)
                self.assertAlmostEqual(
                    row["historical_implied_distance_km"],
                    row["lap_length_km"] * row["observed_race_laps_median"],
                    places=5,
                )
                self.assertEqual(row["status"], "historical_comparison_only_not_approved_game_input")
            else:
                self.assertIsNone(row["observed_race_laps_median"])
                self.assertIsNone(row["historical_implied_distance_km"])
                self.assertEqual(row["status"], "no_2024_reference_geometry_only")

    def test_both_german_circuits_remain_explicit_without_historical_data(self):
        report = build_historical_distance_audit_v273()
        rows = {row["gp"]: row for row in report["rows"]}
        for gp in ("Hockenheim", "Nürburgring"):
            self.assertEqual(rows[gp]["status"], "no_2024_reference_geometry_only")
            self.assertIsNone(rows[gp]["game_race_laps"])

    def test_rejects_wrong_schema_and_wrong_source_year(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "reference.json"
            path.write_text(json.dumps({"schema": "wrong", "source_year": 2024}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "schema"):
                build_historical_distance_audit_v273(path)
            path.write_text(json.dumps({
                "schema": "jeu-f1-historical-race-reference-v123",
                "source_year": 2023,
            }), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "2024"):
                build_historical_distance_audit_v273(path)


if __name__ == "__main__":
    unittest.main()
