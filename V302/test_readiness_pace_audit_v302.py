import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V302.readiness_pace_audit_v302 import audit_neutral_base_chronos_v302


class ReadinessPaceAuditV302Tests(unittest.TestCase):
    def test_audits_all_18_neutral_chronos_without_claiming_driver_pace(self):
        report = audit_neutral_base_chronos_v302()
        self.assertEqual(report["status"], "available")
        self.assertEqual(report["base_chrono_count"], 18)
        self.assertEqual(report["grand_prix_order"], list(OFFICIAL_GPS))
        self.assertEqual(report["driver_pace_status"], "missing")


if __name__ == "__main__":
    unittest.main()
