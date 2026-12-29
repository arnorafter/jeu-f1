import unittest
from V307.circuit_empirical_demand_v307 import (
    CIRCUIT_DEMAND_V307, EXPECTED_CIRCUITS_V307, validate_circuit_demand_v307,
)

class TestCircuitEmpiricalDemandV307(unittest.TestCase):
    def test_exact_18_gp_coverage(self):
        self.assertEqual(tuple(x["gp"] for x in CIRCUIT_DEMAND_V307), EXPECTED_CIRCUITS_V307)
        self.assertEqual(len(CIRCUIT_DEMAND_V307), 18)

    def test_source_classes_are_not_conflated(self):
        kinds = [x["telemetry_kind"] for x in CIRCUIT_DEMAND_V307]
        self.assertEqual(kinds.count("raw"), 13)
        self.assertEqual(kinds.count("aggregate"), 3)
        self.assertEqual(kinds.count("geometry_only"), 2)

    def test_missing_values_are_not_imputed(self):
        by_gp = {x["gp"]: x for x in CIRCUIT_DEMAND_V307}
        for gp in ("Hockenheim", "Nürburgring"):
            self.assertIsNone(by_gp[gp]["brake_active_time_pct"])
            self.assertIsNone(by_gp[gp]["full_throttle_time_pct"])
        for gp in ("Silverstone", "Belgique", "Bahreïn"):
            self.assertIsNone(by_gp[gp]["brake_active_distance_pct"])
            self.assertIsNone(by_gp[gp]["full_throttle_distance_pct"])

    def test_sample_volume_only_exists_where_measured(self):
        by_gp = {x["gp"]: x for x in CIRCUIT_DEMAND_V307}
        measured = [x for x in CIRCUIT_DEMAND_V307 if x["telemetry_kind"] != "geometry_only"]
        self.assertEqual(len(measured), 16)
        for row in measured:
            self.assertGreater(row["valid_samples"], 0)
            self.assertGreater(row["average_speed_kmh"], 0)
            self.assertGreater(row["estimated_brake_active_seconds_per_lap"], 0)
        for gp in ("Hockenheim", "Nürburgring"):
            self.assertNotIn("valid_samples", by_gp[gp])
            self.assertNotIn("average_speed_kmh", by_gp[gp])

    def test_validation(self):
        validate_circuit_demand_v307()

if __name__ == "__main__":
    unittest.main()
