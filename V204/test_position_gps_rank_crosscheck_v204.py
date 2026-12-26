from __future__ import annotations

import unittest
from datetime import datetime, timezone

from V204.audit_position_gps_rank_crosscheck_v204 import first_following_timestamp, gps_bracket_timestamps, position_order


class PositionGpsCrosscheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.t0 = datetime(2024, 1, 1, tzinfo=timezone.utc)
        self.t1 = datetime(2024, 1, 1, 0, 0, 1, tzinfo=timezone.utc)
        self.t2 = datetime(2024, 1, 1, 0, 0, 2, tzinfo=timezone.utc)

    def test_position_order(self) -> None:
        self.assertEqual(position_order(1, 2), "ATTACKER_AHEAD")
        self.assertEqual(position_order(2, 1), "DEFENDER_AHEAD")
        self.assertEqual(position_order(2, 2), "SAME_POSITION")

    def test_first_following_timestamp_is_strictly_after(self) -> None:
        self.assertEqual(first_following_timestamp([self.t0, self.t1, self.t2], self.t1), self.t2)

    def test_no_following_timestamp(self) -> None:
        self.assertIsNone(first_following_timestamp([self.t0, self.t1], self.t2))

    def test_gps_bracket_encloses_target(self) -> None:
        before, after = gps_bracket_timestamps([self.t0, self.t2], self.t1)
        self.assertEqual(before, self.t0)
        self.assertEqual(after, self.t2)

    def test_exact_timestamp_is_same_bracket(self) -> None:
        before, after = gps_bracket_timestamps([self.t0, self.t1, self.t2], self.t1)
        self.assertEqual(before, self.t1)
        self.assertEqual(after, self.t1)


if __name__ == "__main__":
    unittest.main()
