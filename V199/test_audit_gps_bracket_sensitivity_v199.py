import unittest

from V199.audit_gps_bracket_sensitivity_v199 import classify_bracket


class V199Tests(unittest.TestCase):
    def test_bracket_supports_recorded_position_when_both_gps_sides_agree(self):
        self.assertEqual(
            classify_bracket("ATTACKER_AHEAD", "ATTACKER_AHEAD", "ATTACKER_AHEAD", False),
            "GPS_BRACKET_SUPPORTS_POSITION",
        )

    def test_bracket_disagrees_when_both_gps_sides_show_other_driver_ahead(self):
        self.assertEqual(
            classify_bracket("ATTACKER_AHEAD", "DEFENDER_AHEAD", "DEFENDER_AHEAD", False),
            "GPS_BRACKET_DISAGREES_WITH_POSITION",
        )

    def test_bracket_spans_change_without_arbitration(self):
        self.assertEqual(
            classify_bracket("ATTACKER_AHEAD", "DEFENDER_AHEAD", "ATTACKER_AHEAD", False),
            "GPS_BRACKET_SPANS_ORDER_CHANGE",
        )

    def test_missing_side_remains_unresolved(self):
        self.assertEqual(
            classify_bracket("ATTACKER_AHEAD", None, "ATTACKER_AHEAD", False),
            "NO_COMPLETE_GPS_BRACKET",
        )


if __name__ == "__main__":
    unittest.main()
