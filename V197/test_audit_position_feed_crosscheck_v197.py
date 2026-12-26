import unittest

from V197.audit_position_feed_crosscheck_v197 import compare_position_samples


class V197Tests(unittest.TestCase):
    def test_exact_event_snapshot_and_first_following_rank_reversal(self):
        event = {
            "candidate": {
                "session_key": 100,
                "date": "2024-01-01T00:00:10+00:00",
                "overtaking_driver_number": 55,
                "overtaken_driver_number": 44,
            },
            "position_samples_by_driver": {
                "55": [
                    {"date": "2024-01-01T00:00:10+00:00", "position": 5},
                    {"date": "2024-01-01T00:00:12+00:00", "position": 6},
                ],
                "44": [
                    {"date": "2024-01-01T00:00:10+00:00", "position": 6},
                    {"date": "2024-01-01T00:00:12+00:00", "position": 5},
                ],
            },
        }
        gps = {"transition": "POSITIVE_TO_NEGATIVE"}
        result = compare_position_samples(event, gps)
        self.assertEqual(result["event_time_snapshot"]["order"], "ATTACKER_AHEAD")
        self.assertEqual(result["first_following_common_snapshot"]["order"], "DEFENDER_AHEAD")
        self.assertEqual(result["position_order_transition"], "ATTACKER_AHEAD_TO_DEFENDER_AHEAD")
        self.assertEqual(result["cross_source_check"], "POSITION_AND_GPS_TRANSITION_AGREE")
        self.assertFalse(result["pass_confirmed"])

    def test_position_feed_can_disagree_with_gps_projection(self):
        event = {
            "candidate": {
                "session_key": 100, "date": "2024-01-01T00:00:10+00:00",
                "overtaking_driver_number": 20, "overtaken_driver_number": 23,
            },
            "position_samples_by_driver": {
                "20": [
                    {"date": "2024-01-01T00:00:10+00:00", "position": 13},
                    {"date": "2024-01-01T00:00:11+00:00", "position": 14},
                ],
                "23": [
                    {"date": "2024-01-01T00:00:10+00:00", "position": 14},
                    {"date": "2024-01-01T00:00:11+00:00", "position": 13},
                ],
            },
        }
        result = compare_position_samples(event, {"transition": "NO_SIGN_CHANGE"})
        self.assertEqual(result["cross_source_check"], "POSITION_REVERSAL_BUT_GPS_NO_SIGN_CHANGE")

    def test_missing_following_common_sample_is_not_invented(self):
        event = {
            "candidate": {
                "session_key": 100, "date": "2024-01-01T00:00:10+00:00",
                "overtaking_driver_number": 4, "overtaken_driver_number": 14,
            },
            "position_samples_by_driver": {
                "4": [{"date": "2024-01-01T00:00:10+00:00", "position": 1}],
                "14": [{"date": "2024-01-01T00:00:10+00:00", "position": 2}],
            },
        }
        result = compare_position_samples(event, None)
        self.assertEqual(result["status"], "EVENT_TIME_PAIR_SNAPSHOT_ONLY")
        self.assertIsNone(result["first_following_common_snapshot"])
        self.assertFalse(result["pass_confirmed"])


if __name__ == "__main__":
    unittest.main()
