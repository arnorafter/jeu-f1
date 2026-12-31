import unittest
from unittest.mock import patch

from V359.driver_pace_readiness_audit_v359 import audit_driver_pace_readiness_v359


class DriverPaceReadinessAuditTestsV359(unittest.TestCase):
    def test_reports_frozen_v318_calibration_and_v319_bridge_as_available(self):
        report = audit_driver_pace_readiness_v359()
        self.assertEqual(report["status"], "available")
        self.assertEqual(report["calibration_version"], "V318")
        self.assertEqual(report["bridge_version"], "V319")
        self.assertEqual(report["driver_count"], 18)
        self.assertEqual(report["gp_count"], 18)
        self.assertEqual(report["driver_gp_rows"], 324)
        self.assertTrue(report["production_calibration_frozen"])
        self.assertTrue(report["reflexes_excluded_from_chronometry"])

    def test_rejects_calibration_that_is_not_frozen(self):
        invalid = {
            "version": "V318",
            "status": "candidate",
            "driver_count": 18,
            "gp_count": 18,
            "driver_gp_rows": 324,
            "production_calibration_frozen": True,
        }
        with patch(
            "V359.driver_pace_readiness_audit_v359.audit_frozen_calibration_v318",
            return_value=invalid,
        ):
            with self.assertRaisesRegex(ValueError, "status"):
                audit_driver_pace_readiness_v359()

    def test_rejects_incomplete_driver_gp_coverage(self):
        invalid = {
            "version": "V318",
            "status": "user_approved_frozen",
            "driver_count": 18,
            "gp_count": 18,
            "driver_gp_rows": 323,
            "production_calibration_frozen": True,
        }
        with patch(
            "V359.driver_pace_readiness_audit_v359.audit_frozen_calibration_v318",
            return_value=invalid,
        ):
            with self.assertRaisesRegex(ValueError, "driver_gp_rows"):
                audit_driver_pace_readiness_v359()


if __name__ == "__main__":
    unittest.main()
