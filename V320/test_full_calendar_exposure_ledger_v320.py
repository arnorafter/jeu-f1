"""Tests for the complete V320 18-GP / 108-cell exposure ledger."""
import unittest
from V320.full_calendar_exposure_ledger_v320 import (
    V320_REPORT, build_v320_full_calendar_ledger, validate_v320_full_calendar_ledger,
)

class V320Tests(unittest.TestCase):
    def test_exactly_18_gps_and_108_feature_cells(self):
        report = build_v320_full_calendar_ledger()
        self.assertEqual(report["summary"]["gp_count"], 18)
        self.assertEqual(report["summary"]["gp_feature_cells"], 108)
        self.assertEqual(len(report["circuits"]), 18)
        self.assertEqual(len(report["rows"]), 108)

    def test_every_gp_has_six_geometry_candidates(self):
        for circuit in V320_REPORT["circuits"]:
            cells = [r for r in V320_REPORT["rows"] if r["gp"] == circuit["gp"]]
            self.assertEqual(len(cells), 6)
            self.assertTrue(all(r["geometry_candidate_m"] >= 0 for r in cells))

    def test_measured_telemetry_is_never_fabricated(self):
        self.assertEqual(V320_REPORT["summary"]["measured_feature_distance_cells"], 0)
        self.assertTrue(all(r["measured_feature_distance_m"] is None for r in V320_REPORT["rows"]))
        self.assertEqual(V320_REPORT["summary"]["telemetry_sources"],
                         {"raw": 13, "aggregate": 3, "geometry_only": 2})

    def test_global_geometry_totals_and_governance(self):
        self.assertEqual(V320_REPORT["summary"]["geometry_feature_totals_m"],
                         {"braking_performance_strong_m": 19612.726,
                          "braking_mastery_medium_m": 21871.522,
                          "fast_corner_m": 16888.619,
                          "slow_corner_m": 11270.847,
                          "acceleration_out_corner_m": 5485.368,
                          "acceleration_relaunch_m": 7954.668})
        self.assertTrue(validate_v320_full_calendar_ledger(V320_REPORT))

    def test_rejects_missing_gp(self):
        report = build_v320_full_calendar_ledger()
        report["circuits"].pop()
        with self.assertRaises(ValueError):
            validate_v320_full_calendar_ledger(report)

if __name__ == "__main__":
    unittest.main()
