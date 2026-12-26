import unittest

from V200.audit_gps_bracket_temporal_support_v200 import analyze_brackets, distribution, nearest_rank_percentile


def snapshot(before, after, status="GPS_BRACKET_SUPPORTS_POSITION", same=False):
    return {
        "position_timestamp": "2024-01-01T00:00:01+00:00",
        "seconds_from_candidate_event": 0.0,
        "position_order": "ATTACKER_AHEAD",
        "bracket_status": status,
        "gps_sample_before_or_at": (
            {"timestamp": before, "gps_order": "ATTACKER_AHEAD"} if before else None
        ),
        "gps_sample_after_or_at": (
            {"timestamp": after, "gps_order": "ATTACKER_AHEAD"} if after else None
        ),
        "same_gps_timestamp_bracket": same,
    }


class V200Tests(unittest.TestCase):
    def test_exact_timestamp_has_zero_width(self):
        result = analyze_brackets({"schema": "V199_TEST", "events": [{
            "circuit": "Test GP", "snapshots": [snapshot(
                "2024-01-01T00:00:01+00:00", "2024-01-01T00:00:01+00:00", same=True
            )]
        }]})
        row = result["snapshots"][0]
        self.assertEqual(row["bracket_width_s"], 0.0)
        self.assertEqual(row["before_offset_s"], 0.0)
        self.assertEqual(row["after_offset_s"], 0.0)
        self.assertFalse(row["pass_confirmed"])

    def test_bracket_width_and_offsets_are_calculated_without_interpolation(self):
        result = analyze_brackets({"events": [{
            "circuit": "Test GP", "snapshots": [snapshot(
                "2024-01-01T00:00:00.800+00:00", "2024-01-01T00:00:01.300+00:00"
            )]
        }]})
        row = result["snapshots"][0]
        self.assertEqual(row["before_offset_s"], 0.2)
        self.assertEqual(row["after_offset_s"], 0.3)
        self.assertEqual(row["bracket_width_s"], 0.5)
        self.assertEqual(result["summary"]["complete_brackets"], 1)

    def test_incomplete_bracket_remains_explicit(self):
        result = analyze_brackets({"events": [{
            "circuit": "Test GP", "snapshots": [snapshot(None, "2024-01-01T00:00:01.300+00:00")]
        }]})
        self.assertIsNone(result["snapshots"][0]["bracket_width_s"])
        self.assertEqual(result["summary"]["incomplete_brackets"], 1)

    def test_reversed_or_non_enclosing_bracket_is_rejected(self):
        with self.assertRaises(ValueError):
            analyze_brackets({"events": [{
                "circuit": "Test GP", "snapshots": [snapshot(
                    "2024-01-01T00:00:01.200+00:00", "2024-01-01T00:00:01.300+00:00"
                )]
            }]})

    def test_percentile_uses_nearest_rank(self):
        self.assertEqual(nearest_rank_percentile([0.1, 0.2, 0.3, 0.4], 95), 0.4)
        self.assertEqual(distribution([0.1, 0.2])["median_s"], 0.15)


if __name__ == "__main__":
    unittest.main()
