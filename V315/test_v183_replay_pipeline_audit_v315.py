import unittest
from V315.v183_replay_pipeline_audit_v315 import build_pipeline_audit_v315, validate_pipeline_audit_v315

class V315PipelineAuditTests(unittest.TestCase):
    def test_pipeline_inventory(self):
        result=build_pipeline_audit_v315()
        self.assertEqual(result["stage_count"],10)
        self.assertIn("car/GPS synchronization",[x["stage"] for x in result["stages"]])
        self.assertIn("lap selection",[x["stage"] for x in result["stages"]])

    def test_limits_are_explicit(self):
        result=build_pipeline_audit_v315()
        self.assertEqual(len(result["known_limits"]),3)
        self.assertFalse(result["root_cause_established"])
        self.assertFalse(result["replay_completed"])
        self.assertFalse(result["promotion_allowed"])

    def test_game_calibration_untouched(self):
        result=build_pipeline_audit_v315()
        self.assertFalse(result["pilot_scores_modified"])
        self.assertFalse(result["v4_coefficients_modified"])
        self.assertFalse(result["game_rules_modified"])

    def test_validator(self):
        self.assertEqual(validate_pipeline_audit_v315()["stage_count"],10)

if __name__=="__main__":
    unittest.main()
