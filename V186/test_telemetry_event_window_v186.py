import unittest
import numpy as np
from V186.telemetry_event_window_v186 import interval_centered_signals


class IntervalCenteredWindowTests(unittest.TestCase):
    def test_constant_speed_has_zero_acceleration_and_brake_majority(self):
        t = np.arange(0, 3.01, .2)
        result = interval_centered_signals(t, np.full(len(t), 180.0),
                                           np.r_[np.zeros(2), np.ones(len(t)-2)])
        self.assertTrue(result["window_valid"][2:-2].all())
        self.assertTrue(result["brake_active"][2:-2].all())
        self.assertTrue(np.all(np.abs(result["acceleration_mps2"][2:-2]) < 1e-8))

    def test_four_sample_4hz_window_counts_sample_support_at_edges(self):
        t = np.arange(0, 3.84 + 1e-9, .24)
        result = interval_centered_signals(t, np.full(len(t), 180.0),
                                           np.ones(len(t)))
        self.assertTrue(result["window_valid"][2:-2].all())
        self.assertTrue(result["brake_active"][2:-2].all())

    def test_linear_speed_ramp_recovers_acceleration(self):
        t = np.arange(0, 3.01, .2)
        speed_kmh = (50.0 + 8.0*t) * 3.6
        result = interval_centered_signals(t, speed_kmh, np.zeros(len(t)))
        valid = result["window_valid"]
        self.assertTrue(valid.any())
        np.testing.assert_allclose(result["acceleration_mps2"][valid], 8.0, atol=1e-8)
        self.assertFalse(result["brake_active"][valid].any())

    def test_gap_over_075_invalidates_windows_crossing_it(self):
        t = np.array([0, .2, .4, .6, .8, 1.0, 2.0, 2.2, 2.4, 2.6, 2.8])
        result = interval_centered_signals(t, np.full(len(t), 200.0), np.ones(len(t)))
        self.assertEqual(result["window_valid"].tolist(),
                         [True, True, True, True, True, False, True, True, True, True])

    def test_median5_filter_is_opt_in_and_suppresses_single_speed_spike(self):
        t = np.arange(0, 4.01, .2)
        speed = np.full(len(t), 180.0)
        speed[len(speed)//2] += 90.0
        brake = np.zeros(len(t))
        baseline = interval_centered_signals(t, speed, brake)
        filtered = interval_centered_signals(t, speed, brake, speed_filter="median5")
        self.assertEqual(baseline["speed_filter"], "none")
        self.assertEqual(filtered["speed_filter"], "median5")
        self.assertGreater(np.nanmax(np.abs(baseline["acceleration_mps2"])),
                           np.nanmax(np.abs(filtered["acceleration_mps2"])))
        np.testing.assert_allclose(filtered["acceleration_mps2"][filtered["window_valid"]], 0.0, atol=1e-8)

    def test_unknown_speed_filter_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "speed_filter"):
            interval_centered_signals([0, .2, .4], [100, 101, 102], [0, 0, 0],
                                      speed_filter="median7")

    def test_requires_strictly_increasing_timestamps(self):
        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            interval_centered_signals([0, .2, .2], [100, 101, 102], [0, 0, 0])


if __name__ == "__main__":
    unittest.main()
