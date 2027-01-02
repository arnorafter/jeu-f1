import json
import unittest
from pathlib import Path

DATA = Path(__file__).with_name("telemetry_alignment_audit_v397.json")


class TestTelemetryAlignmentAuditV397(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(DATA.read_text(encoding="utf-8"))
        cls.by_gp = {row["circuit"]: row for row in cls.data["circuits"]}

    def test_exactly_eight_circuits_pass_full_resolution_six_lap_alignment(self):
        passed = {gp for gp, row in self.by_gp.items() if row["status"] == "pass"}
        self.assertEqual(passed, {
            "Mexico", "Canada", "Brazil", "Australia", "Espagne",
            "Autriche", "Chine", "Japon",
        })

    def test_abudhabi_and_zandvoort_are_rejected(self):
        self.assertEqual(self.by_gp["Abu Dhabi"]["status"], "reject")
        self.assertGreater(self.by_gp["Abu Dhabi"]["max_alignment_rmse_m"], 10)
        self.assertEqual(self.by_gp["Zandvoort"]["status"], "reject")
        self.assertGreater(self.by_gp["Zandvoort"]["max_alignment_rmse_m"], 10)

    def test_each_pass_has_six_weather_verified_laps_and_geometry_quality(self):
        for row in self.data["circuits"]:
            if row["status"] == "pass":
                self.assertEqual(row["lap_count"], 6)
                self.assertEqual(row["dry_weather_verified_laps"], 6)
                self.assertLess(row["max_alignment_rmse_m"], 10)
                self.assertGreaterEqual(row["min_centerline_coverage_pct"], 95)
                self.assertGreaterEqual(row["min_direction_consistency_pct"], 95)
                self.assertLessEqual(abs(row["length_error_pct"]), 1)

    def test_source_hashes_and_v182_thresholds_are_recorded(self):
        self.assertEqual(len(self.data["source_sha256"]), 3)
        self.assertEqual(self.data["method"]["thresholds"]["max_alignment_rmse_m"], 10)
        self.assertEqual(len(self.by_gp), 10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
