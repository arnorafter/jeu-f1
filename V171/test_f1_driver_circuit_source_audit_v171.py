import unittest
from V171.f1_driver_circuit_source_audit_v171 import DIRECT_TRAITS, audit_source_contract_v171, load_manifest_v171

class V171SourceContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = load_manifest_v171()
    def test_exact_game_roster_is_18_drivers(self):
        result = audit_source_contract_v171(self.manifest)
        self.assertEqual((result["game_drivers"],result["teams"]),(18,6))
        names=[name for team in self.manifest["game_roster"] for name in team["drivers"]]
        self.assertIn("Damon Hill",names)
        self.assertIn("Michael Schumacher",names)
        self.assertIn("Max Verstappen",names)
    def test_only_six_direct_characteristics_are_in_contract(self):
        self.assertEqual(len(DIRECT_TRAITS),6)
        self.assertEqual(tuple(self.manifest["six_direct_lap_time_characteristics"]),DIRECT_TRAITS)
        self.assertFalse(self.manifest["pilot_score_source_status"]["six_direct_scores_joined"])
    def test_18_circuit_evidence_coverage(self):
        result=audit_source_contract_v171(self.manifest)
        self.assertEqual((result["circuits"],result["continuous_telemetry"],result["aggregate_only"],result["no_telemetry"]),(18,13,3,2))
    def test_no_circuit_is_mislabeled_race_sim_ready(self):
        self.assertTrue(all(not row["race_sim_ready"] for row in self.manifest["circuits"]))
    def test_no_calculation_or_qualification_work_is_started(self):
        result=audit_source_contract_v171(self.manifest)
        self.assertFalse(result["lap_time_calculation_enabled"])
        self.assertFalse(result["qualification_characteristic_started"])
    def test_bad_roster_is_rejected(self):
        broken=dict(self.manifest); broken["game_roster"]=self.manifest["game_roster"][:-1]
        with self.assertRaises(ValueError): audit_source_contract_v171(broken)

if __name__ == "__main__":
    unittest.main()
