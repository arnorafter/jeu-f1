import unittest
from unittest.mock import patch

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V302.readiness_pace_audit_v302 import audit_neutral_base_chronos_v302


class ReadinessPaceAuditV302Tests(unittest.TestCase):
    def test_audits_all_18_neutral_chronos_without_claiming_driver_pace(self):
        report = audit_neutral_base_chronos_v302()
        self.assertEqual(report["status"], "available")
        self.assertEqual(report["base_chrono_count"], 18)
        self.assertEqual(report["grand_prix_order"], list(OFFICIAL_GPS))
        self.assertEqual(report["driver_pace_status"], "missing")
        self.assertIn("No approved", report["driver_pace_reason"])

    def test_rejects_missing_or_reordered_grand_prix_chronos(self):
        invalid = dict.fromkeys(OFFICIAL_GPS[:-1], 90.0)
        with patch("V302.readiness_pace_audit_v302.build_circuit_base_chrono_by_gp_v275", return_value=invalid):
            with self.assertRaisesRegex(ValueError, "exactly 18"):
                audit_neutral_base_chronos_v302()

        reordered = dict(reversed(list(dict.fromkeys((gp, 90.0) for gp in OFFICIAL_GPS).items())))
        with patch("V302.readiness_pace_audit_v302.build_circuit_base_chrono_by_gp_v275", return_value=reordered):
            with self.assertRaisesRegex(ValueError, "official Grand Prix order"):
                audit_neutral_base_chronos_v302()

    def test_rejects_non_numeric_boolean_and_non_positive_chronos(self):
        for bad_value in (True, "90.0", 0, -1):
            values = dict.fromkeys(OFFICIAL_GPS, 90.0)
            values[OFFICIAL_GPS[0]] = bad_value
            with self.subTest(value=bad_value):
                with patch("V302.readiness_pace_audit_v302.build_circuit_base_chrono_by_gp_v275", return_value=values):
                    with self.assertRaisesRegex(ValueError, "invalid neutral circuit chrono"):
                        audit_neutral_base_chronos_v302()


if __name__ == "__main__":
    unittest.main()
