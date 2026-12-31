from __future__ import annotations

import unittest

from V246.practice_race_setup_bridge_v246 import (
    attach_practice_race_setup_status_v246,
    build_practice_race_setup_status_v246,
)


class PracticeRaceSetupBridgeV246Tests(unittest.TestCase):
    def test_reports_available_race_binding_without_claiming_it_was_used(self):
        status = build_practice_race_setup_status_v246()
        self.assertEqual(status["version"], "V246")
        self.assertTrue(status["free_practice_feedback_available"])
        self.assertEqual(status["shared_targets_loaded"], 324)
        self.assertEqual(status["engine_targets_required"], 216)
        self.assertEqual(status["engine_targets_approved"], 216)
        self.assertEqual(status["engine_calibration_status"], "APPROVED")
        self.assertTrue(status["setup_penalty_calculation_available"])
        self.assertFalse(status["setup_penalty_applied_to_race"])
        self.assertEqual(status["race_engine_integration"], "V253_BOUND_VIA_V257_TO_V119")
        self.assertFalse(status["hidden_optima_exposed"])
        self.assertIn("54 fiches", status["message"])

    def test_reports_penalty_bound_when_v119_confirms_v257_preparation(self):
        original = {
            "version": "V119",
            "engine_plans_ready": True,
            "opponent_ai": {
                "all_18_drivers_have_approved_race_setup_penalty": True,
            },
        }
        enriched = attach_practice_race_setup_status_v246(original)
        self.assertTrue(enriched["setup_integration"]["setup_penalty_applied_to_race"])
        self.assertIn("V253", enriched["setup_integration"]["message"])
        self.assertNotIn("setup_integration", original)

    def test_does_not_claim_race_penalty_for_practice_only_response(self):
        enriched = attach_practice_race_setup_status_v246(
            {"version": "V236", "session_count": 3}
        )
        self.assertFalse(enriched["setup_integration"]["setup_penalty_applied_to_race"])
        self.assertEqual(enriched["setup_integration"]["race_engine_integration"],
                         "V253_BOUND_VIA_V257_TO_V119")

    def test_rejects_non_object_response(self):
        with self.assertRaises(TypeError):
            attach_practice_race_setup_status_v246([])


if __name__ == "__main__":
    unittest.main()
