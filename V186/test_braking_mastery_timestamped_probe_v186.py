import unittest

from V186.braking_mastery_timestamped_probe_v186 import analyze_braking_trace


class TimestampedBrakingProbeTests(unittest.TestCase):
    def test_inactive_samples_are_not_compressed_into_a_false_event(self):
        rows = [
            {"t": 0.0, "speed_mps": 60, "brake": 100},
            {"t": 0.1, "speed_mps": 58, "brake": 100},
            {"t": 0.2, "speed_mps": 56, "brake": 0},
            {"t": 0.3, "speed_mps": 54, "brake": 100},
            {"t": 0.4, "speed_mps": 52, "brake": 100},
        ]
        result = analyze_braking_trace(rows, min_event_samples=2)
        self.assertEqual(result["event_count"], 2)
        self.assertEqual([e["sample_count"] for e in result["events"]], [2, 2])

    def test_large_timestamp_gap_splits_events(self):
        rows = [
            {"t": 0.0, "speed_mps": 60, "brake": 100},
            {"t": 0.1, "speed_mps": 58, "brake": 100},
            {"t": 0.2, "speed_mps": 56, "brake": 100},
            {"t": 1.5, "speed_mps": 54, "brake": 100},
            {"t": 1.6, "speed_mps": 52, "brake": 100},
            {"t": 1.7, "speed_mps": 50, "brake": 100},
        ]
        result = analyze_braking_trace(rows, min_event_samples=3)
        self.assertEqual(result["event_count"], 2)

    def test_smooth_constant_deceleration_has_zero_jerk(self):
        rows = [
            {"t": i * 0.1, "speed_mps": 60 - i * 1.0, "brake": 100}
            for i in range(6)
        ]
        result = analyze_braking_trace(rows)
        self.assertEqual(result["event_count"], 1)
        self.assertAlmostEqual(result["events"][0]["median_abs_jerk_mps3"], 0.0)

    def test_duplicate_timestamps_are_rejected(self):
        rows = [
            {"t": 0.0, "speed_mps": 60, "brake": 100},
            {"t": 0.0, "speed_mps": 59, "brake": 100},
        ]
        with self.assertRaises(ValueError):
            analyze_braking_trace(rows)


if __name__ == "__main__":
    unittest.main()
