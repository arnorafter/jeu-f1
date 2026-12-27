import json
import unittest
from V281.driver_characteristics_audit_v281 import build_driver_characteristics_audit_v281

class DriverCharacteristicsAuditV281Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_driver_characteristics_audit_v281()
        print("V281_DRIVER_CHARACTERISTICS_AUDIT=" + json.dumps(cls.report, ensure_ascii=False))

    def test_all_twelve_attributes_and_all_eighteen_drivers_are_audited(self):
        self.assertEqual(self.report["driver_count"], 18)
        self.assertEqual(self.report["attribute_count"], 12)
        self.assertEqual(len(self.report["attributes"]), 12)

    def test_every_attribute_has_a_source_usage_record(self):
        self.assertEqual(set(self.report["source_usage"]), set(self.report["attributes"]))

if __name__ == "__main__":
    unittest.main()
