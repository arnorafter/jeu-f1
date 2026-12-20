import math
import unittest

from V137.f1_gps_portion_alignment_v137 import (
    align_gps_to_track_v137,
    build_category_time_profile_v137,
    build_point_to_portion_map_v137,
)


class V137GPSPortionAlignmentTests(unittest.TestCase):
    def setUp(self):
        self.track = [
            (0.0, 0.0), (20.0, 0.0), (35.0, 8.0), (40.0, 25.0),
            (28.0, 42.0), (8.0, 48.0), (-12.0, 38.0), (-22.0, 18.0),
            (-18.0, -4.0), (-5.0, -16.0),
        ]

    def test_alignment_recovers_circular_offset_and_similarity_transform(self):
        offset = 4
        gps = []
        angle = 0.35
        scale = 1.07
        for i in range(len(self.track)):
            x, y = self.track[(offset + i) % len(self.track)]
            gps.append(((x * math.cos(angle) - y * math.sin(angle)) / scale + 120.0,
                        (x * math.sin(angle) + y * math.cos(angle)) / scale - 55.0))
        result = align_gps_to_track_v137(self.track, gps, sample_count=40)
        self.assertEqual(result["offset_index"], offset)
        self.assertEqual(result["direction"], "forward")
        self.assertFalse(result["mirrored"])
        self.assertAlmostEqual(result["scale"], scale, places=2)
        self.assertLess(result["rmse_m"], 0.5)

    def test_wrapped_portions_cover_every_source_point_exactly_once(self):
        portions = [
            {"start": 8, "end": 1, "category": "straight", "length": 20},
            {"start": 2, "end": 4, "category": "slow", "length": 15},
            {"start": 5, "end": 7, "category": "fast", "length": 15},
        ]
        mapping = build_point_to_portion_map_v137(10, portions)
        self.assertEqual(len(mapping), 10)
        self.assertEqual(mapping, (0, 0, 1, 1, 1, 2, 2, 2, 0, 0))

    def test_point_map_rejects_gaps_and_overlaps(self):
        with self.assertRaisesRegex(ValueError, "unassigned"):
            build_point_to_portion_map_v137(10, [{"start": 0, "end": 3}])
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            build_point_to_portion_map_v137(10, [
                {"start": 0, "end": 5}, {"start": 5, "end": 9}
            ])

    def test_category_profile_integrates_speed_and_reconciles_lap_time(self):
        portions = [
            {"start": 0, "end": 3, "category": "straight", "length": 40.0},
            {"start": 4, "end": 7, "category": "slow", "length": 40.0},
        ]
        result = build_category_time_profile_v137(
            location_timestamps_s=[0.0, 1.0, 2.0, 3.0, 4.0],
            car_timestamps_s=[0.0, 1.0, 2.0, 3.0, 4.0],
            car_speeds_kmh=[36.0, 36.0, 36.0, 36.0, 36.0],
            lap_start_s=0.0,
            lap_end_s=4.0,
            point_count=8,
            lap_start_point_index=0,
            portions=portions,
        )
        self.assertAlmostEqual(sum(result["category_times_s"].values()), 4.0)
        self.assertAlmostEqual(result["category_times_s"]["straight"], 2.0)
        self.assertAlmostEqual(result["category_times_s"]["slow"], 2.0)
        self.assertAlmostEqual(result["category_speeds_kmh"]["straight"], 72.0)
        self.assertFalse(result["simulation_started"])

    def test_invalid_time_order_and_speed_coverage_are_rejected(self):
        portions = [{"start": 0, "end": 7, "category": "straight", "length": 80.0}]
        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            build_category_time_profile_v137(
                location_timestamps_s=[0.0, 1.0, 1.0],
                car_timestamps_s=[0.0, 1.0, 2.0],
                car_speeds_kmh=[36.0, 36.0, 36.0],
                lap_start_s=0.0, lap_end_s=2.0, point_count=8,
                lap_start_point_index=0, portions=portions,
            )
        with self.assertRaisesRegex(ValueError, "do not cover"):
            build_category_time_profile_v137(
                location_timestamps_s=[0.0, 1.0, 2.0],
                car_timestamps_s=[1.0, 2.0],
                car_speeds_kmh=[36.0, 36.0],
                lap_start_s=0.0, lap_end_s=2.0, point_count=8,
                lap_start_point_index=0, portions=portions,
            )


if __name__ == "__main__":
    unittest.main()
