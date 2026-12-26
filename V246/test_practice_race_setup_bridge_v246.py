from __future__ import annotations

import unittest

from V246.practice_race_setup_bridge_v246 import (
    attach_practice_race_setup_status_v246,
    build_practice_race_setup_status_v246,
)


class PracticeRaceSetupBridgeV246Tests(unittest.TestCase):
    def test_reports_practice_feedback_but_no_race_penalty_application(self):
        status = build_practice_race_setup_status_v246()
        self.assertEqual(status["version"], "V246")
        self.assertTrue(status["free_practice_feedback_available"])
        self.assertEqual(status["shared_targets_loaded"], 324)
        self.assertEqual(status["engine_targets_required"], 216)
        self.assertEqual(status["engine_targets_approved"], 216)
        self.assertEqual(status["engine_calibration_status"], "APPROVED")
        self.assertTrue(status["setup_penalty_calculation_available"])
        self.assertFalse(status["setup_penalty_applied_to_race"])
        self.assertEqual(status["race_engine_integration"], "V253_AVAILABLE_NOT_BOUND_TO_V119")
        self.assertFalse(status["hidden_optima_exposed"])
        self.assertIn("moteur de saison", status["message"])

    def test_attach_preserves_existing_response_and_adds_status(self):
        original = {"version": "V236", "session_count": 3}
        enriched = attach_practice_race_setup_status_v246(original)
        self.assertEqual(enriched["version"], "V236")
        self.assertEqual(enriched["session_count"], 3)
        self.assertIn("setup_integration", enriched)
        self.assertNotIn("setup_integration", original)

    def test_rejects_non_object_response(self):
        with self.assertRaises(TypeError):
            attach_practice_race_setup_status_v246([])


if __name__ == "__main__":
    unittest.main()
