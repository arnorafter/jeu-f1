import unittest
from V460.simple_race_rules_v460 import summarize_race_rules_v460

class V460SimpleRaceRulesTests(unittest.TestCase):
    def test_no_duel_keeps_gameplay_simple(self):
        result = summarize_race_rules_v460({"duels_checked": 0, "results": []})
        self.assertFalse(result["collision_simulation"])
        self.assertEqual(result["track_limit_violation_samples"], 0)
        self.assertEqual(result["overtakes"], "DECIDED_BY_V101_RACE_TIMING_AND_CLASSIFICATION")

    def test_one_wheel_out_is_tolerated(self):
        result = summarize_race_rules_v460({"duels_checked": 1, "results": [{"status": "PASS", "violation_count": 0}]})
        self.assertEqual(result["track_limit_violation_samples"], 0)

    def test_two_or_more_wheels_out_is_violation(self):
        result = summarize_race_rules_v460({"duels_checked": 1, "results": [{"status": "FAIL_TWO_OR_MORE_WHEELS_OUT", "violation_count": 2}]})
        self.assertEqual(result["track_limit_violation_samples"], 2)

    def test_invalid_audit_is_rejected(self):
        with self.assertRaises(ValueError):
            summarize_race_rules_v460({"duels_checked": 1, "results": []})
        with self.assertRaises(ValueError):
            summarize_race_rules_v460({"duels_checked": 1, "results": [{"status": "PASS", "violation_count": 2}]})

if __name__ == "__main__":
    unittest.main(verbosity=2)