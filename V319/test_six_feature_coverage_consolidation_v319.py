"""Tests for V319 18-GP × six-feature coverage consolidation."""
import unittest

from V319.six_feature_coverage_consolidation_v319 import (
    build_v319_coverage, validate_v319_report, FEATURE_TO_INTERVAL,
)


class V319CoverageTests(unittest.TestCase):
    def test_empty_input_is_explicitly_missing_not_fabricated(self):
        report = build_v319_coverage()
        self.assertEqual(report["summary"]["gp_feature_cells"], 108)
        self.assertEqual(report["summary"]["cells_with_allocated_intervals"], 0)
        self.assertEqual(report["summary"]["cells_missing_intervals"], 108)
        self.assertEqual(report["summary"]["telemetry_sources"],
                         {"raw": 13, "aggregate": 3, "geometry_only": 2})
        self.assertTrue(validate_v319_report(report))

    def test_candidate_intervals_are_allocated_once(self):
        report = build_v319_coverage({
            "Canada": [
                {"feature": "braking_strong", "start_m": 0, "end_m": 100},
                {"feature": "fast_corner", "start_m": 50, "end_m": 150},
                {"feature": "relaunch", "start_m": 125, "end_m": 200},
            ]
        })
        canada = {r["feature"]: r for r in report["rows"] if r["gp"] == "Canada"}
        self.assertEqual(canada["braking_performance_strong_m"]["allocated_distance_m"], 100)
        self.assertEqual(canada["fast_corner_m"]["allocated_distance_m"], 50)
        self.assertEqual(canada["acceleration_relaunch_m"]["allocated_distance_m"], 50)
        self.assertEqual(report["summary"]["cells_with_allocated_intervals"], 3)
        self.assertTrue(report["per_gp"][2]["distance_conservation_ok"])

    def test_missing_telemetry_stays_missing_even_with_geometry(self):
        report = build_v319_coverage()
        for gp in ("Hockenheim", "Nürburgring"):
            rows = [r for r in report["rows"] if r["gp"] == gp]
            self.assertTrue(all(r["telemetry_valid_samples"] is None for r in rows))
            self.assertTrue(all(r["allocated_distance_m"] == 0 for r in rows))

    def test_unknown_gp_rejected(self):
        with self.assertRaises(ValueError):
            build_v319_coverage({"Monaco": []})

    def test_unknown_feature_rejected_by_v318_allocator(self):
        with self.assertRaises(ValueError):
            build_v319_coverage({"Canada": [
                {"feature": "invented_feature", "start_m": 0, "end_m": 10}
            ]})

    def test_feature_contract_is_six_fields(self):
        self.assertEqual(len(FEATURE_TO_INTERVAL), 6)


if __name__ == "__main__":
    unittest.main()
