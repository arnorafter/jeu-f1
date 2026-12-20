import unittest

from V139.f1_gps_portion_timing_v139 import summarize_gps_portion_timing_v139


class V139Tests(unittest.TestCase):
    def setUp(self):
        self.projection = {
            "projections": [
                {"portion_index": 0},
                {"portion_index": 0},
                {"portion_index": 1},
                {"portion_index": 1},
            ]
        }

    def test_elapsed_time_is_conserved_and_split_at_portion_boundary(self):
        result = summarize_gps_portion_timing_v139(
            projection_result=self.projection,
            timestamps=[0, 2, 6, 9],
        )
        self.assertEqual(result["elapsed_s"], 9)
        self.assertEqual(result["portions"][0]["elapsed_s"], 4)
        self.assertEqual(result["portions"][1]["elapsed_s"], 5)
        self.assertTrue(result["allocation_conserves_elapsed_time"])
        self.assertFalse(result["production_chronos_modified"])

    def test_timezone_aware_iso_timestamps_are_supported(self):
        result = summarize_gps_portion_timing_v139(
            projection_result={"projections": [{"portion_index": 2}, {"portion_index": 2}]},
            timestamps=["2026-12-20T22:00:00Z", "2026-12-20T22:00:03Z"],
        )
        self.assertEqual(result["portions"][0]["elapsed_s"], 3)

    def test_rejects_mismatched_or_non_monotonic_timestamps(self):
        with self.assertRaisesRegex(ValueError, "count"):
            summarize_gps_portion_timing_v139(
                projection_result=self.projection, timestamps=[0, 1]
            )
        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            summarize_gps_portion_timing_v139(
                projection_result=self.projection, timestamps=[0, 2, 2, 3]
            )

    def test_rejects_timezone_naive_iso_timestamps(self):
        with self.assertRaisesRegex(ValueError, "timezone"):
            summarize_gps_portion_timing_v139(
                projection_result={"projections": [{"portion_index": 0}, {"portion_index": 0}]},
                timestamps=["2026-12-20T22:00:00", "2026-12-20T22:00:01"],
            )


if __name__ == "__main__":
    unittest.main()
