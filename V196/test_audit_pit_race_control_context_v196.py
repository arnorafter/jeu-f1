import unittest

from V196.audit_pit_race_control_context_v196 import (
    _mentions_driver,
    _nearest_before_after,
    audit_race_context,
)
from datetime import datetime, timezone


class V196Tests(unittest.TestCase):
    def test_driver_mentions_are_specific(self):
        self.assertTrue(_mentions_driver("INCIDENT INVOLVING CARS 44 (HAM) AND 55 (SAI)", 44))
        self.assertTrue(_mentions_driver("INCIDENT INVOLVING CARS 44 (HAM) AND 55 (SAI)", 55))
        self.assertFalse(_mentions_driver("CAR 144 TIME DELETED", 44))

    def test_nearest_pit_records_keep_signed_offsets(self):
        rows = [
            {"date": "2024-01-01T00:00:00+00:00", "driver_number": 4},
            {"date": "2024-01-01T00:02:00+00:00", "driver_number": 4},
        ]
        result = _nearest_before_after(rows, datetime(2024, 1, 1, 0, 1, tzinfo=timezone.utc))
        self.assertEqual(result["nearest_before_or_at"]["seconds_from_candidate_event"], -60.0)
        self.assertEqual(result["nearest_after_or_at"]["seconds_from_candidate_event"], 60.0)

    def test_event_join_preserves_all_candidates_and_never_confirms_pass(self):
        event = {
            "candidate": {
                "session_key": 100, "date": "2024-01-01T00:01:00+00:00",
                "overtaking_driver_number": 4, "overtaken_driver_number": 14,
                "position": 5,
            },
            "pit_context_for_pair": [
                {"date": "2024-01-01T00:00:00+00:00", "driver_number": 4, "lap_number": 2},
                {"date": "2024-01-01T00:02:00+00:00", "driver_number": 14, "lap_number": 3},
            ],
            "race_control_context_for_pair": [
                {"date": "2024-01-01T00:01:01+00:00", "message": "INCIDENT INVOLVING CARS 4 (A) AND 14 (B)", "category": "Other"},
            ],
        }
        v190 = {"circuits": [{"target": "Abu Dhabi", "status": "SAMPLED", "sampled_events": [event]}]}
        v195 = {"events": [{
            "session_key": 100, "event_date": "2024-01-01T00:01:00+00:00",
            "attacker_driver_number": 4, "defender_driver_number": 14,
            "status": "BRACKETED_BY_RECORDED_COMMON_SAMPLES",
            "transition": "NO_SIGN_CHANGE",
            "immediately_before": {"attacker_minus_defender_gap_m": -1.0},
            "immediately_after": {"attacker_minus_defender_gap_m": -2.0},
        }]}
        result = audit_race_context(v190, v195)
        row = result["events"][0]
        self.assertEqual(result["summary"]["candidate_events"], 1)
        self.assertFalse(row["pass_confirmed"])
        self.assertEqual(row["longitudinal_transition_v195"], "NO_SIGN_CHANGE")
        self.assertEqual(row["race_control_context"]["records_mentioning_both_candidate_drivers"], 1)
        self.assertEqual(row["pit_context"]["4"]["nearest_before_or_at"]["seconds_from_candidate_event"], -60.0)
        self.assertEqual(row["pit_context"]["14"]["nearest_after_or_at"]["seconds_from_candidate_event"], 60.0)


if __name__ == "__main__":
    unittest.main()
