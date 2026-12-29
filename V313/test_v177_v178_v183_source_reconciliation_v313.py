import unittest
from V313.v177_v178_v183_source_reconciliation_v313 import (
    build_reconciliation_v313, validate_reconciliation_v313,
)

class TestV313SourceReconciliation(unittest.TestCase):
    def test_exact_cross_version_cell_counts(self):
        result = validate_reconciliation_v313()
        self.assertEqual(result["v177_v178_base_unchanged_braking_corner_cells"], 12)
        self.assertEqual(result["v177_v178_base_changed_acceleration_cells"], 6)
        self.assertEqual(result["v178_v183_overlap_changed_braking_corner_cells"], 12)
        self.assertEqual(result["v178_v183_overlap_changed_acceleration_cells"], 6)

    def test_zero_v178_baselines_are_preserved(self):
        rows = [r for r in build_reconciliation_v313()["rows"]
                if r["comparison"] == "V178_to_V183_broad"
                and r["feature"] == "acceleration_out_corner"
                and r["circuit"] in ("Canada", "Japan")]
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(r["v178_m"] == 0 for r in rows))

    def test_diagnostic_only(self):
        result = build_reconciliation_v313()
        self.assertFalse(result["promotion_allowed"])
        self.assertFalse(result["pilot_seconds_or_coefficients_modified"])
        self.assertEqual(len(result["rows"]), 36)

if __name__ == "__main__":
    unittest.main()
