import unittest
from datetime import datetime, timezone

from V198.audit_position_gps_pointwise_v198 import (
    gps_order,
    gps_pair_sample_offsets_s,
    position_order,
)


class V198Tests(unittest.TestCase):
    def test_position_and_gps_order_use_same_direction_convention(self):
        self.assertEqual(position_order(5, 6), "ATTACKER_AHEAD")
        self.assertEqual(position_order(6, 5), "DEFENDER_AHEAD")
        self.assertEqual(gps_order(1.2), "ATTACKER_AHEAD")
        self.assertEqual(gps_order(-1.2), "DEFENDER_AHEAD")
        self.assertEqual(gps_order(0.0), "SAME_POSITION")

    def test_rank_and_gps_disagreement_remains_a_disagreement(self):
        self.assertNotEqual(position_order(5, 6), gps_order(-2.9))
        self.assertEqual(position_order(6, 5), gps_order(-2.9))


    def test_gps_pair_sample_skew_is_signed_and_explicit(self):
        attacker = {"gps_sample_timestamp": "2024-01-01T00:00:00.125+00:00"}
        defender = {"gps_sample_timestamp": "2024-01-01T00:00:00+00:00"}
        self.assertEqual(gps_pair_sample_offsets_s(attacker, defender), (0.125, 0.125))
        self.assertEqual(gps_pair_sample_offsets_s(defender, attacker), (-0.125, 0.125))


if __name__ == "__main__":
    unittest.main()
