import unittest

from V307.circuit_empirical_demand_v307 import CIRCUIT_DEMAND_V307
from V308.circuit_portion_exposure_v308 import PORTION_COUNTS_V308
from V309.circuit_source_reconciliation_v309 import (
    RECONCILED_INVENTORY_V309,
    V307_TO_V308,
    validate_reconciled_inventory_v309,
)


class TestCircuitSourceReconciliationV309(unittest.TestCase):
    def test_exact_18_gp_one_to_one_reconciliation(self):
        self.assertEqual(len(RECONCILED_INVENTORY_V309), 18)
        self.assertEqual(len(V307_TO_V308), 18)
        self.assertEqual(set(V307_TO_V308), {row["gp"] for row in CIRCUIT_DEMAND_V307})
        self.assertEqual(set(V307_TO_V308.values()), set(PORTION_COUNTS_V308))
        self.assertEqual(len(set(V307_TO_V308.values())), 18)

    def test_missing_telemetry_is_not_filled(self):
        for row in RECONCILED_INVENTORY_V309:
            if row["telemetry_kind"] == "geometry_only":
                self.assertIsNone(row["valid_samples"])
                self.assertIsNone(row["brake_active_time_pct"])
                self.assertIsNone(row["brake_active_distance_pct"])
                self.assertIsNone(row["full_throttle_time_pct"])
                self.assertIsNone(row["full_throttle_distance_pct"])
            elif row["telemetry_kind"] == "aggregate":
                self.assertIsNone(row["brake_active_distance_pct"])
                self.assertIsNone(row["full_throttle_distance_pct"])

    def test_qualitative_counts_are_not_exposure_fields(self):
        for row in RECONCILED_INVENTORY_V309:
            self.assertIsInstance(row["portion_category_counts"], dict)
            self.assertGreater(row["portion_count_total"], 0)
            self.assertNotIn("seconds_per_point", row)
            self.assertNotIn("physical_exposure_pct", row)

    def test_full_validation(self):
        validate_reconciled_inventory_v309()


if __name__ == "__main__":
    unittest.main()
