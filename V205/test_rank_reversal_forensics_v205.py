from __future__ import annotations

import unittest

from V205.audit_rank_reversal_forensics_v205 import audit_rank_reversal_cases


def bracket(offset_before: float, offset_after: float, distance_before: float = 7.0, distance_after: float = 8.0):
    return {
        "before_or_at": {"seconds_from_target_snapshot": offset_before, "pairwise_distance_m": distance_before},
        "after_or_at": {"seconds_from_target_snapshot": offset_after, "pairwise_distance_m": distance_after},
        "same_gps_timestamp": False,
    }


def reversal(circuit: str, elapsed: float, event_gps=None, next_gps=None):
    return {
        "circuit": circuit,
        "session_key": 123,
        "event_date": "2024-01-01T12:00:00+00:00",
        "attacker_driver_number": 4,
        "defender_driver_number": 11,
        "position_order_changed_at_next_snapshot": True,
        "event_position_snapshot": {
            "timestamp": "2024-01-01T12:00:00+00:00",
            "position_order": "ATTACKER_AHEAD",
        },
        "first_following_position_snapshot": {
            "timestamp": f"2024-01-01T12:00:{elapsed:06.3f}+00:00",
            "position_order": "DEFENDER_AHEAD",
        },
        "event_gps_bracket": event_gps,
        "next_position_gps_bracket": next_gps,
    }


class RankReversalForensicsTests(unittest.TestCase):
    def test_extracts_only_rank_reversals_and_preserves_no_confirmation(self):
        source = {
            "schema": "V204_POSITION_GPS_RANK_CROSSCHECK_V1",
            "events": [
                reversal("Bahrain", 1.894, bracket(-0.1, 0.1), bracket(-0.2, 0.2)),
                {**reversal("Other", 2.0), "position_order_changed_at_next_snapshot": False},
            ],
        }
        result = audit_rank_reversal_cases(source)
        self.assertEqual(result["summary"]["rank_reversal_cases"], 1)
        self.assertEqual(result["cases"][0]["evidence_status"], "RANK_REVERSAL_WITH_TWO_GPS_BRACKETS")
        self.assertFalse(result["cases"][0]["pass_confirmed"])
        self.assertEqual(result["summary"]["confirmed_passes"], 0)

    def test_missing_japan_gps_is_not_filled_or_inferred(self):
        result = audit_rank_reversal_cases({"events": [reversal("Japan", 0.035)]})
        case = result["cases"][0]
        self.assertIsNone(case["event_gps_support"])
        self.assertIsNone(case["next_gps_support"])
        self.assertEqual(case["evidence_status"], "RANK_REVERSAL_WITHOUT_GPS_BRACKETS")
        self.assertFalse(case["pass_confirmed"])

    def test_zero_point_distance_does_not_confirm_a_pass(self):
        zero = bracket(0.0, 0.0, 0.0, 0.0)
        result = audit_rank_reversal_cases({"events": [reversal("Australia", 0.388, zero, zero)]})
        self.assertEqual(result["summary"]["confirmed_passes"], 0)
        self.assertFalse(result["cases"][0]["pass_confirmed"])

    def test_rejects_non_chronological_following_snapshot(self):
        row = reversal("Spain", 0.0)
        row["first_following_position_snapshot"]["timestamp"] = row["event_position_snapshot"]["timestamp"]
        with self.assertRaises(ValueError):
            audit_rank_reversal_cases({"events": [row]})

    def test_rejects_unexpected_order_direction(self):
        row = reversal("Spain", 1.0)
        row["first_following_position_snapshot"]["position_order"] = "ATTACKER_AHEAD"
        with self.assertRaises(ValueError):
            audit_rank_reversal_cases({"events": [row]})


if __name__ == "__main__":
    unittest.main()
