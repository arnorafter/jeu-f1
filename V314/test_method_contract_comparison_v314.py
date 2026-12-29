import unittest
from V314.method_contract_comparison_v314 import validate_method_contracts_v314

class TestV314MethodContracts(unittest.TestCase):
    def test_v178_and_v183_broad_acceleration_contract_matches(self):
        r = validate_method_contracts_v314()
        self.assertTrue(r["v178_v183_same_acceleration_contract"])

    def test_brake_active_gate_is_common_to_all_versions(self):
        r = validate_method_contracts_v314()
        self.assertTrue(r["brake_active_share_gate_common"])

    def test_scope_overlap_is_three_circuits(self):
        r = validate_method_contracts_v314()
        self.assertEqual(r["common_circuits"], ("Canada", "Japan", "Austria"))

    def test_no_unjustified_promotion(self):
        r = validate_method_contracts_v314()
        self.assertFalse(r["numerical_root_cause_established"])
        self.assertFalse(r["promotion_allowed"])

if __name__ == "__main__":
    unittest.main()
