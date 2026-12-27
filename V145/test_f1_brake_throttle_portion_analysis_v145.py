import unittest

from V145.f1_brake_throttle_portion_analysis_v145 import (
    map_car_data_exposure_to_portions_v145,
    compare_six_pilot_portion_signatures_v145,
)


class V145AustraliaTelemetryTests(unittest.TestCase):
    def setUp(self):
        self.track = [(0.0, 0.0), (100.0, 0.0), (100.0, 100.0), (0.0, 100.0)]
        self.portions = [
            {"start": 0, "end": 0, "category": "straight", "length_m": 100.0},
            {"start": 1, "end": 1, "category": "fast", "length_m": 100.0},
            {"start": 2, "end": 2, "category": "medium", "length_m": 100.0},
            {"start": 3, "end": 3, "category": "slow", "length_m": 100.0},
        ]
        self.alignment = {
            "scale": 1.0, "rotation_rad": 0.0, "translation_x_m": 0.0,
            "translation_y_m": 0.0, "mirrored": False, "direction": "forward",
        }

    def test_intervals_are_allocated_once_without_double_count(self):
        gps = [
            (10.0, 0.0), (90.0, 0.0), (100.0, 40.0), (100.0, 80.0),
            (60.0, 100.0), (20.0, 100.0), (0.0, 50.0),
        ]
        gps_times = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
        car = [
            {"timestamp_s": 0.0, "brake": 0, "throttle": 100, "speed": 250},
            {"timestamp_s": 0.5, "brake": 100, "throttle": 20, "speed": 180},
            {"timestamp_s": 1.5, "brake": 0, "throttle": 45, "speed": 120},
            {"timestamp_s": 2.5, "brake": 0, "throttle": 95, "speed": 220},
        ]
        report = map_car_data_exposure_to_portions_v145(
            track_points=self.track, gps_points=gps, gps_timestamps_s=gps_times,
            alignment=self.alignment, portions=self.portions, car_data_samples=car,
        )
        self.assertTrue(report["time_conserved"])
        self.assertAlmostEqual(report["allocated_elapsed_s"], 0.5, places=8)
        self.assertAlmostEqual(sum(x["duration_s"] for x in report["portions"]), 0.5, places=8)
        self.assertEqual(report["excluded_interval_count"], 2)
        self.assertAlmostEqual(report["excluded_interval_s"], 2.0, places=8)
        self.assertLessEqual(len({x["portion_index"] for x in report["portions"]}), 4)

    def test_invalid_non_monotonic_car_timestamps_are_rejected(self):
        gps = [(10.0, 0.0), (90.0, 0.0), (100.0, 80.0)]
        car = [
            {"timestamp_s": 0.0, "brake": 0, "throttle": 100, "speed": 200},
            {"timestamp_s": 0.0, "brake": 0, "throttle": 100, "speed": 200},
        ]
        with self.assertRaises(ValueError):
            map_car_data_exposure_to_portions_v145(
                track_points=self.track, gps_points=gps, gps_timestamps_s=[0.0, 1.0, 2.0],
                alignment=self.alignment, portions=self.portions, car_data_samples=car,
            )

    def test_car_data_intervals_crossing_gps_dropouts_are_excluded(self):
        gps = [(10.0, 0.0), (90.0, 0.0), (100.0, 80.0), (20.0, 100.0)]
        gps_times = [0.0, 0.5, 2.0, 2.5]
        car = [
            {"driver_number": 81, "timestamp_s": 0.1, "brake": 0, "throttle": 100, "speed": 200},
            {"driver_number": 81, "timestamp_s": 0.3, "brake": 10, "throttle": 90, "speed": 190},
            {"driver_number": 81, "timestamp_s": 1.0, "brake": 20, "throttle": 80, "speed": 180},
            {"driver_number": 81, "timestamp_s": 1.5, "brake": 30, "throttle": 70, "speed": 170},
            {"driver_number": 81, "timestamp_s": 2.2, "brake": 40, "throttle": 60, "speed": 160},
            {"driver_number": 81, "timestamp_s": 2.4, "brake": 50, "throttle": 50, "speed": 150},
        ]
        report = map_car_data_exposure_to_portions_v145(
            track_points=self.track, gps_points=gps, gps_timestamps_s=gps_times,
            alignment=self.alignment, portions=self.portions, car_data_samples=car,
        )
        self.assertTrue(report["time_conserved"])
        self.assertEqual(report["excluded_gps_gap_interval_count"], 3)
        self.assertAlmostEqual(report["excluded_gps_gap_interval_s"], 1.9, places=7)
        self.assertAlmostEqual(report["elapsed_s"], 0.4, places=7)
        self.assertAlmostEqual(report["allocated_elapsed_s"], 0.4, places=7)

    def test_car_data_driver_number_is_preserved(self):
        gps = [(10.0, 0.0), (90.0, 0.0), (100.0, 80.0)]
        car = [
            {"driver_number": 81, "timestamp_s": 0.0, "brake": 0, "throttle": 100, "speed": 200},
            {"driver_number": 81, "timestamp_s": 0.5, "brake": 10, "throttle": 90, "speed": 190},
        ]
        report = map_car_data_exposure_to_portions_v145(
            track_points=self.track, gps_points=gps, gps_timestamps_s=[0.0, 0.5, 1.0],
            alignment=self.alignment, portions=self.portions, car_data_samples=car,
        )
        self.assertEqual(report["driver_number"], 81)

    def test_mixed_or_absent_signatures_are_not_mislabeled_as_braking(self):
        drivers = (1, 55, 11, 16, 4, 81)
        identical = [{
            "driver_number": driver,
            "portion_times_s": {"0": 10.0},
            "exposures": {"portions": [{
                "portion_index": 0, "brake_fraction": 0.2,
                "low_throttle_fraction": 0.1, "mean_speed_kmh": 200.0,
            }]},
        } for driver in drivers]
        neutral = compare_six_pilot_portion_signatures_v145(identical)
        self.assertTrue(all(
            row["dominant_signature"] == "aucune_difference_mesuree"
            for row in neutral["portions"][0]["drivers"]
        ))

        mixed = [{
            "driver_number": driver,
            "portion_times_s": {"0": 10.0 + (1.0 if driver == 81 else 0.0)},
            "exposures": {"portions": [{
                "portion_index": 0,
                "brake_fraction": 0.2 + (0.2 if driver == 81 else 0.0),
                "low_throttle_fraction": 0.1 + (0.2 if driver == 81 else 0.0),
                "mean_speed_kmh": 200.0,
            }]},
        } for driver in drivers]
        mixed_result = compare_six_pilot_portion_signatures_v145(mixed)
        slow = next(row for row in mixed_result["portions"][0]["drivers"]
                    if row["driver_number"] == 81)
        self.assertEqual(slow["dominant_signature"], "signatures_mixtes")

    def test_mixed_driver_numbers_in_one_car_data_lap_are_rejected(self):
        gps = [(10.0, 0.0), (90.0, 0.0), (100.0, 80.0)]
        car = [
            {"driver_number": 81, "timestamp_s": 0.0, "brake": 0, "throttle": 100, "speed": 200},
            {"driver_number": 55, "timestamp_s": 0.5, "brake": 10, "throttle": 90, "speed": 190},
        ]
        with self.assertRaises(ValueError):
            map_car_data_exposure_to_portions_v145(
                track_points=self.track, gps_points=gps, gps_timestamps_s=[0.0, 1.0, 2.0],
                alignment=self.alignment, portions=self.portions, car_data_samples=car,
            )

    def test_six_driver_comparison_uses_common_physical_portions(self):
        reports = []
        for driver in (1, 55, 11, 16, 4, 81):
            reports.append({
                "driver_number": driver,
                "portion_times_s": {"0": 10.0 + (1 if driver == 81 else 0)},
                "exposures": {"portions": [{
                    "portion_index": 0,
                    "brake_fraction": 0.2 + (0.2 if driver == 81 else 0),
                    "low_throttle_fraction": 0.1,
                    "mean_speed_kmh": 200.0,
                }]},
            })
        result = compare_six_pilot_portion_signatures_v145(reports)
        self.assertEqual(result["distinct_physical_portions_compared"], 1)
        slow = next(x for x in result["portions"][0]["drivers"] if x["driver_number"] == 81)
        self.assertEqual(slow["dominant_signature"], "freinage")
        self.assertAlmostEqual(slow["gap_to_fastest_s"], 1.0)


if __name__ == "__main__":
    unittest.main()
