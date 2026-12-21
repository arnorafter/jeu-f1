import unittest

from V140.f1_gps_portion_distance_timing_v140 import summarize_gps_portion_timing_by_distance_v140


class V140DistanceWeightedTimingTests(unittest.TestCase):
    def setUp(self):
        self.track = [(0.0, 0.0), (10.0, 0.0), (20.0, 0.0), (20.0, 10.0), (0.0, 10.0)]
        self.portions = [
            {"start": 0, "end": 1, "category": "straight"},
            {"start": 2, "end": 2, "category": "slow"},
            {"start": 3, "end": 4, "category": "fast"},
        ]

    def test_boundary_interval_is_split_by_crossed_distance_not_half(self):
        projection = {"projections": [
            {"segment_index": 0, "segment_fraction": 0.5},
            {"segment_index": 2, "segment_fraction": 0.5},
        ]}
        result = summarize_gps_portion_timing_by_distance_v140(
            projection_result=projection, timestamps=[0, 10],
            track_points=self.track, portions=self.portions,
        )
        self.assertAlmostEqual(result["portions"][0]["distance_m"], 15.0)
        self.assertAlmostEqual(result["portions"][1]["distance_m"], 5.0)
        self.assertAlmostEqual(result["portions"][0]["elapsed_s"], 7.5)
        self.assertAlmostEqual(result["portions"][1]["elapsed_s"], 2.5)
        self.assertTrue(result["allocation_conserves_elapsed_time"])
        self.assertFalse(result["production_chronos_modified"])

    def test_forward_wrap_across_start_finish_is_supported(self):
        projection = {"projections": [
            {"segment_index": 4, "segment_fraction": 0.5},
            {"segment_index": 0, "segment_fraction": 0.5},
        ]}
        result = summarize_gps_portion_timing_by_distance_v140(
            projection_result=projection, timestamps=[1, 5],
            track_points=self.track, portions=self.portions,
        )
        self.assertAlmostEqual(sum(x["distance_m"] for x in result["portions"]), 10.0)
        self.assertAlmostEqual(sum(x["elapsed_s"] for x in result["portions"]), 4.0)

    def test_reverse_direction_splits_elapsed_time_across_the_correct_portions(self):
        projection = {
            "track_direction": "reverse",
            "projections": [
                {"segment_index": 2, "segment_fraction": 0.5},
                {"segment_index": 1, "segment_fraction": 0.5},
            ],
        }
        result = summarize_gps_portion_timing_by_distance_v140(
            projection_result=projection, timestamps=[0, 10],
            track_points=self.track, portions=self.portions,
        )
        rows = {row["portion_index"]: row for row in result["portions"]}
        self.assertAlmostEqual(rows[1]["distance_m"], 5.0)
        self.assertAlmostEqual(rows[0]["distance_m"], 5.0)
        self.assertAlmostEqual(rows[1]["elapsed_s"], 5.0)
        self.assertAlmostEqual(rows[0]["elapsed_s"], 5.0)
        self.assertTrue(result["allocation_conserves_elapsed_time"])

    def test_rejects_bad_projection_or_time_order(self):
        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            summarize_gps_portion_timing_by_distance_v140(
                projection_result={"projections": [
                    {"segment_index": 0, "segment_fraction": 0.0},
                    {"segment_index": 1, "segment_fraction": 0.0},
                ]}, timestamps=[1, 1], track_points=self.track, portions=self.portions,
            )
        with self.assertRaisesRegex(ValueError, "outside the track"):
            summarize_gps_portion_timing_by_distance_v140(
                projection_result={"projections": [
                    {"segment_index": 0, "segment_fraction": 0.0},
                    {"segment_index": 8, "segment_fraction": 0.0},
                ]}, timestamps=[0, 1], track_points=self.track, portions=self.portions,
            )


if __name__ == "__main__":
    unittest.main()
