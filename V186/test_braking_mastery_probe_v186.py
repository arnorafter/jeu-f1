import unittest

from V186.braking_mastery_probe_v186 import measure_braking_control


class BrakingMasteryProbeTests(unittest.TestCase):
    def test_smooth_progressive_event_has_no_pedal_oscillation(self):
        result = measure_braking_control([0, 20, 40, 60, 80, 100, 75, 50, 25, 0])
        self.assertAlmostEqual(result["pedal_oscillation_index"], 0.0)
        self.assertAlmostEqual(result["release_monotonicity"], 1.0)

    def test_pressure_corrections_are_detected_without_using_peak_as_score(self):
        smooth = measure_braking_control([0, 20, 40, 60, 80, 100, 75, 50, 25, 0])
        corrected = measure_braking_control([0, 20, 40, 60, 80, 100, 70, 90, 60, 40, 45, 20, 0])
        self.assertEqual(smooth["peak_brake_pct"], corrected["peak_brake_pct"])
        self.assertGreater(corrected["pedal_oscillation_index"], smooth["pedal_oscillation_index"])
        self.assertLess(corrected["release_monotonicity"], smooth["release_monotonicity"])

    def test_rejects_bad_or_incomplete_events(self):
        with self.assertRaises(ValueError):
            measure_braking_control([0, 20, 40, 60])
        with self.assertRaises(ValueError):
            measure_braking_control([0, 20, 110, 60, 0])
        with self.assertRaises(ValueError):
            measure_braking_control([0, 0, 0, 0, 0])


if __name__ == "__main__":
    unittest.main()
