import unittest
from V172.f1_portion_demand_audit_v172 import load_portion_inventory_v172, audit_portion_inventory_v172

class V172PortionDemandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=load_portion_inventory_v172()
    def test_18_circuits_and_172_portions(self):
        result=audit_portion_inventory_v172(self.data)
        self.assertEqual((result["circuits"],result["portions"]),(18,172))
    def test_optional_monaco_excluded(self):
        self.assertFalse(any("Monaco" in x["name"] for x in self.data["circuits"]))
    def test_category_totals(self):
        result=audit_portion_inventory_v172(self.data)
        self.assertEqual(result["category_counts"],{
            "braking":52,"straight":51,"sequence":24,"fast_corner":16,
            "slow_corner":5,"relaunch":16,"special_geometry":8})
    def test_no_distance_or_seconds_are_fabricated(self):
        result=audit_portion_inventory_v172(self.data)
        self.assertFalse(result["distance_weighted"])
        self.assertFalse(result["pilot_seconds_calculated"])
    def test_circuit_count_reconciles(self):
        for c in self.data["circuits"]:
            self.assertEqual(sum(c["dominant_category_counts"].values()),c["portion_count"])

if __name__=="__main__":
    unittest.main()
