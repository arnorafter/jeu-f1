import unittest
import numpy as np

from V174.f1_six_feature_telemetry_exposure_v174 import (
    FEATURE_KEYS,
    classify_feature_masks,
    count_events,
    fill_short_gaps,
)


class V174FeatureSegmentationTests(unittest.TestCase):
    def setUp(self):
        n = 16
        self.speed = np.full(n, 120.0)
        self.throttle = np.full(n, 40.0)
        self.brake = np.zeros(n, dtype=bool)
        self.rpm = np.full(n, 10000.0)
        self.curvature = np.zeros(n)
        self.acceleration = np.zeros(n)
        self.dt = np.full(n, 0.25)
        self.time = np.arange(n) * 0.25

        self.brake[0:2] = True
        self.acceleration[0:2] = -20.0
        self.brake[2:4] = True
        self.acceleration[2:4] = -8.0

        self.speed[4:7] = 100.0
        self.curvature[4:7] = 0.003
        self.throttle[7:9] = 100.0
        self.acceleration[7:9] = 2.0

        self.speed[9:12] = 200.0
        self.curvature[9:12] = 0.003
        self.throttle[12:14] = 100.0
        self.acceleration[12:14] = 2.0

    def test_six_masks_are_mutually_exclusive(self):
        valid, distance, masks = classify_feature_masks(
            self.speed, self.throttle, self.brake, self.rpm, self.curvature,
            self.acceleration, self.dt, self.time,
        )
        self.assertEqual(set(masks), set(FEATURE_KEYS))
        matrix = np.vstack([masks[key] for key in FEATURE_KEYS])
        self.assertTrue(np.all(matrix.sum(axis=0) <= 1))
        self.assertTrue(np.all(distance >= 0))
        self.assertTrue(valid.any())

    def test_braking_severity_split(self):
        _, _, masks = classify_feature_masks(
            self.speed, self.throttle, self.brake, self.rpm, self.curvature,
            self.acceleration, self.dt, self.time,
        )
        self.assertTrue(masks["strong_braking"][1])
        self.assertTrue(masks["medium_braking"][2])
        self.assertFalse(masks["strong_braking"][2])
        self.assertFalse(masks["medium_braking"][1])

    def test_fast_and_slow_corner_speed_split(self):
        _, _, masks = classify_feature_masks(
            self.speed, self.throttle, self.brake, self.rpm, self.curvature,
            self.acceleration, self.dt, self.time,
        )
        self.assertTrue(masks["slow_corner"][5])
        self.assertTrue(masks["fast_corner"][10])
        self.assertFalse(masks["fast_corner"][5])
        self.assertFalse(masks["slow_corner"][10])

    def test_acceleration_is_assigned_after_corner_exit_only(self):
        _, _, masks = classify_feature_masks(
            self.speed, self.throttle, self.brake, self.rpm, self.curvature,
            self.acceleration, self.dt, self.time,
        )
        self.assertTrue(masks["accel_after_slow_corner"][7])
        self.assertTrue(masks["accel_after_fast_corner"][12])
        self.assertFalse(masks["slow_corner"][7])
        self.assertFalse(masks["fast_corner"][12])

    def test_gap_closing_only_fills_short_gaps(self):
        mask = np.array([True, False, True, False, False, True])
        dt = np.full(6, 0.25)
        filled = fill_short_gaps(mask, dt, max_gap_s=0.45)
        self.assertTrue(filled[1])
        self.assertFalse(filled[3])
        self.assertFalse(filled[4])

    def test_event_counter_ignores_short_fragments(self):
        mask = np.array([False, True, True, False, True, False])
        dt = np.full(6, 0.25)
        self.assertEqual(count_events(mask, dt, min_duration_s=0.4), 1)


if __name__ == "__main__":
    unittest.main()
