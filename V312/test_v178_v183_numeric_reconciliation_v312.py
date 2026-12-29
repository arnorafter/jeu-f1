import unittest
from V312.v178_v183_numeric_reconciliation_v312 import (
    DATA, build_audit_v312, validate_audit_v312,
)


class TestV312NumericReconciliation(unittest.TestCase):
    def test_exact_three_circuit_overlap(self):
        self.assertEqual(set(DATA), {"Canada", "Japan", "Austria"})

    def test_v183_broad_changes_only_acceleration_vs_strict(self):
        result = validate_audit_v312()
        self.assertEqual(result["v183_braking_corner_values_unchanged_between_strict_broad"], 12)
        self.assertEqual(result["v183_acceleration_values_changed_between_strict_broad"], 6)

    def test_v178_zero_out_corner_is_not_percent_imputed(self):
        rows = [r for r in build_audit_v312()["rows"]
                if r["feature"] == "acceleration_out_corner" and r["circuit"] in ("Canada", "Japan")]
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(r["v178_m"] == 0 and r["broad_vs_v178_pct"] is None for r in rows))

    def test_all_18_deltas_are_explicit(self):
        result = build_audit_v312()
        self.assertEqual(len(result["rows"]), 18)
        self.assertTrue(all("broad_vs_v178_delta_m" in r for r in result["rows"]))
        self.assertFalse(result["promotion_allowed"])


if __name__ == "__main__":
    unittest.main()
