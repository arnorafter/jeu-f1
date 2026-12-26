import unittest
from datetime import datetime, timezone

from V195.audit_bracketed_order_transitions_v195 import (
    bracket_common_samples,
    gap_transition,
)


class V195Tests(unittest.TestCase):
    def test_detects_sign_transition_from_immediate_common_samples(self):
        times = [
            {"date": "2024-01-01T00:00:09+00:00"},
            {"date": "2024-01-01T00:00:10+00:00"},
            {"date": "2024-01-01T00:00:11+00:00"},
        ]
        result = bracket_common_samples(
            times, times,
            attacker_progress=[48.0, 51.0, 54.0],
            defender_progress=[50.0, 50.0, 50.0],
            event_time=datetime(2024, 1, 1, 0, 0, 10, tzinfo=timezone.utc),
            track_length_m=100.0,
        )
        self.assertEqual(result["status"], "BRACKETED_BY_RECORDED_COMMON_SAMPLES")
        self.assertEqual(result["transition"], "NEGATIVE_TO_POSITIVE")
        self.assertEqual(result["immediately_before"]["offset_from_event_s"], -1.0)
        self.assertEqual(result["immediately_after"]["offset_from_event_s"], 1.0)

    def test_does_not_invent_missing_pre_or_post_sample(self):
        rows = [{"date": "2024-01-01T00:00:10+00:00"}]
        result = bracket_common_samples(
            rows, rows, [5.0], [4.0],
            datetime(2024, 1, 1, 0, 0, 10, tzinfo=timezone.utc), 100.0,
        )
        self.assertEqual(result["status"], "NO_PRE_AND_POST_COMMON_SAMPLE")
        self.assertIsNone(result["transition"])

    def test_gap_transition_labels(self):
        self.assertEqual(gap_transition(2.0, 3.0), "NO_SIGN_CHANGE")
        self.assertEqual(gap_transition(-2.0, 3.0), "NEGATIVE_TO_POSITIVE")
        self.assertEqual(gap_transition(2.0, -3.0), "POSITIVE_TO_NEGATIVE")
        self.assertEqual(gap_transition(0.0, 3.0), "TO_OR_FROM_ZERO")


if __name__ == "__main__":
    unittest.main()
