import unittest

from imola_segment_context_v365 import audit_longest_segment_context_v365


class ImolaSegmentContextTests(unittest.TestCase):
    def test_long_segment_context_is_reported_without_certifying_straightness(self):
        track = {
            "points": [
                [-398.317767, -382.046500],
                [-385.747197, -383.298368],
                [41.199499, -366.370890],
                [46.777276, -368.521071],
                [52.538287, -381.006740],
            ]
        }
        result = audit_longest_segment_context_v365(track)
        self.assertEqual(result["segment_index"], 1)
        self.assertEqual(result["segment_length_m"], 427.28)
        self.assertEqual(result["entry_heading_delta_deg"], 7.96)
        self.assertEqual(result["exit_heading_delta_deg"], 23.35)
        self.assertEqual(
            result["interpretation"],
            "ENDPOINT_ALIGNMENT_ONLY_NOT_STRAIGHT_CERTIFICATION",
        )

    def test_shorter_segments_are_not_selected(self):
        track = {"points": [[0, 0], [1, 0], [10, 0], [10, 2], [11, 2]]}
        result = audit_longest_segment_context_v365(track)
        self.assertEqual(result["segment_index"], 1)
        self.assertEqual(result["segment_length_m"], 9.0)

    def test_rejects_non_finite_coordinates(self):
        with self.assertRaises(ValueError):
            audit_longest_segment_context_v365(
                {"points": [[0, 0], [1, 0], [float("nan"), 1], [2, 2]]}
            )

    def test_rejects_zero_length_segments(self):
        with self.assertRaises(ValueError):
            audit_longest_segment_context_v365(
                {"points": [[0, 0], [1, 0], [1, 0], [2, 1]]}
            )

    def test_requires_adjacent_context(self):
        with self.assertRaises(ValueError):
            audit_longest_segment_context_v365(
                {"points": [[0, 0], [100, 0], [101, 0], [102, 0]]}
            )


if __name__ == "__main__":
    unittest.main()
