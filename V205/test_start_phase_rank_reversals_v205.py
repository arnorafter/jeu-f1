from __future__ import annotations

import unittest
from datetime import datetime, timezone

from V205.audit_start_phase_rank_reversals_v205 import (
    build_start_phase_review,
    nearest_rows,
    seconds_between,
)


class StartPhaseReviewTests(unittest.TestCase):
    def test_seconds_between(self) -> None:
        self.assertEqual(
            seconds_between("2024-01-01T00:00:10Z", "2024-01-01T00:00:03Z"),
            7.0,
        )

    def test_nearest_rows_keeps_before_and_after(self) -> None:
        target = datetime(2024, 1, 1, 0, 0, 1, tzinfo=timezone.utc)
        rows = [
            {"date": "2024-01-01T00:00:00Z", "speed": 100},
            {"date": "2024-01-01T00:00:02Z", "speed": 120},
        ]
        result = nearest_rows(rows, target)
        self.assertEqual(result["before_or_at"]["speed"], 100)
        self.assertEqual(result["after_or_at"]["speed"], 120)

    def test_nearest_rows_sorts_unsorted_source_samples(self) -> None:
        target = datetime(2024, 1, 1, 0, 0, 1, tzinfo=timezone.utc)
        rows = [
            {"date": "2024-01-01T00:00:02Z", "speed": 120},
            {"date": "2024-01-01T00:00:00Z", "speed": 100},
            {"date": "2024-01-01T00:00:03Z", "speed": 130},
        ]
        result = nearest_rows(rows, target)
        self.assertEqual(result["before_or_at"]["speed"], 100)
        self.assertEqual(result["after_or_at"]["speed"], 120)

    def test_build_review_extracts_start_offset_and_rank_reversal(self) -> None:
        candidate = {
            "date": "2024-01-01T00:00:10Z",
            "session_key": 1,
            "meeting_key": 2,
            "overtaking_driver_number": 4,
            "overtaken_driver_number": 11,
            "position": 5,
        }
        v190 = {
            "schema": "v190",
            "circuits": [{
                "target": "Test",
                "sampled_events": [{
                    "candidate": candidate,
                    "race_control_context_for_pair": [{
                        "date": "2024-01-01T00:00:03Z",
                        "category": "SessionStatus",
                        "message": "SESSION STARTED",
                    }],
                    "pit_context_for_pair": [],
                    "position_samples_by_driver": {
                        "4": [{"date": candidate["date"], "position": 1}],
                        "11": [{"date": candidate["date"], "position": 6}],
                    },
                    "car_data_samples_by_driver": {"4": [], "11": []},
                    "on_track_status": "UNCLASSIFIED",
                }],
            }],
        }
        v192 = {"schema": "v192", "circuits": [{"target": "Test", "events": []}]}
        v204 = {
            "schema": "v204",
            "events": [{
                "circuit": "Test",
                "event_date": candidate["date"],
                "attacker_driver_number": 4,
                "defender_driver_number": 11,
                "position_order_changed_at_next_snapshot": True,
                "event_position_snapshot": {"position_order": "ATTACKER_AHEAD"},
                "first_following_position_snapshot": {"position_order": "DEFENDER_AHEAD"},
                "event_gps_bracket": None,
            }],
        }
        result = build_start_phase_review(v190, v192, v204)
        self.assertEqual(result["summary"]["rank_reversal_cases"], 1)
        self.assertEqual(result["summary"]["session_start_offset_min_s"], 7.0)
        self.assertFalse(result["cases"][0]["pass_confirmed"])

    def test_ignores_events_without_rank_reversal(self) -> None:
        result = build_start_phase_review(
            {"circuits": []}, {"circuits": []},
            {"events": [{"position_order_changed_at_next_snapshot": False}]},
        )
        self.assertEqual(result["summary"]["rank_reversal_cases"], 0)

    def test_race_control_window_is_validated(self) -> None:
        with self.assertRaises(ValueError):
            build_start_phase_review({}, {}, {}, race_control_window_s=-1)


if __name__ == "__main__":
    unittest.main()
