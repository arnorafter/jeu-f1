from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from V245.setup_optima_readiness_v245 import build_setup_optima_readiness_report_v245


class SetupOptimaReadinessV245Tests(unittest.TestCase):
    def test_real_snapshots_are_loaded_but_missing_engine_calibration_blocks_calculation(self):
        with tempfile.TemporaryDirectory() as temp:
            report = build_setup_optima_readiness_report_v245(
                calibration_path=Path(temp) / "not-yet-approved.json"
            )
        self.assertEqual(report["official_gp_count"], 18)
        self.assertEqual(report["weather_count"], 3)
        self.assertEqual(report["shared_targets_required"], 324)
        self.assertEqual(report["shared_targets_loaded"], 324)
        self.assertEqual(report["engine_targets_required"], 216)
        self.assertEqual(report["engine_targets_approved"], 0)
        self.assertEqual(report["engine_calibration_status"], "MISSING")
        self.assertFalse(report["ready_for_penalty_calculation"])
        self.assertFalse(report["hidden_optima_exposed"])

    def test_invalid_engine_calibration_is_reported_as_blocked_not_used(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "engine.json"
            path.write_text(json.dumps({
                "version": "WRONG_VERSION", "season": 2027, "records": []
            }), encoding="utf-8")
            report = build_setup_optima_readiness_report_v245(calibration_path=path)
        self.assertEqual(report["engine_calibration_status"], "INVALID")
        self.assertEqual(report["engine_targets_approved"], 0)
        self.assertFalse(report["ready_for_penalty_calculation"])
        self.assertEqual(report["reason"], "ENGINE_SESSION_CALIBRATION_INVALID")

    def test_approved_full_scale_calibration_is_ready_without_exposing_values(self):
        report = build_setup_optima_readiness_report_v245()
        self.assertEqual(report["engine_targets_approved"], 216)
        self.assertEqual(report["engine_calibration_status"], "APPROVED")
        self.assertTrue(report["ready_for_penalty_calculation"])
        self.assertFalse(report["hidden_optima_exposed"])
        self.assertNotIn("records", report)
        self.assertNotIn("optima", report)
        self.assertNotIn("targets", report)

    def test_no_optimum_values_are_returned(self):
        report = build_setup_optima_readiness_report_v245()
        self.assertNotIn("records", report)
        self.assertNotIn("optima", report)
        self.assertNotIn("targets", report)


if __name__ == "__main__":
    unittest.main()
