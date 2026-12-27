import unittest

from V186.reconstructed_six_feature_engine_v186 import (
    BRAKING_SPLIT_MPS2, classify_six_features,
)


def sample(t, **overrides):
    row = {
        "timestamp_s": t, "speed_kmh": 100.0, "throttle_pct": 20.0,
        "brake_pct": 0.0, "deceleration_mps2": 0.0,
        "acceleration_mps2": 0.0, "geometry_class": "other",
        "post_corner_zone": "none", "throttle_delta_pct": 0.0,
    }
    row.update(overrides)
    return row


class ReconstructedEngineTests(unittest.TestCase):
    def test_requires_monotonic_timestamps(self):
        with self.assertRaises(ValueError):
            classify_six_features([sample(0), sample(1), sample(0.5)])

    def test_exclusive_assignment_and_distance_conservation(self):
        rows = [sample(t, geometry_class="fast_corner") for t in (0, .25, .5, .75, 1, 1.25, 1.5)]
        result = classify_six_features(rows)
        self.assertTrue(result["exclusive_assignment"])
        self.assertAlmostEqual(sum(result["feature_distance_m"].values()), result["classified_distance_m"], places=2)
        self.assertGreater(result["feature_distance_m"]["fast_corner"], 0)

    def test_large_telemetry_gap_is_excluded(self):
        rows = [sample(0), sample(.25), sample(2.0), sample(2.25), sample(2.5)]
        self.assertGreater(classify_six_features(rows)["excluded_gap_s"], 1.0)

    def test_frozen_braking_threshold_is_not_reoptimized(self):
        self.assertEqual(BRAKING_SPLIT_MPS2, 22.222222)

    def test_acceleration_out_corner_uses_sixty_percent_throttle_not_delta(self):
        rows = [sample(t, speed_kmh=100 + 7.2*t, throttle_pct=65, post_corner_zone="out_corner") for t in (0, .25, .5, .75, 1, 1.25, 1.5)]
        result = classify_six_features(rows)
        self.assertGreater(result["feature_distance_m"]["acceleration_out_corner"], 0)

    def test_relaunch_requires_ninety_five_percent_throttle(self):
        rows = [sample(t, speed_kmh=100 + 7.2*t, throttle_pct=94, post_corner_zone="relaunch") for t in (0, .25, .5, .75, 1, 1.25, 1.5)]
        result = classify_six_features(rows)
        self.assertEqual(result["feature_distance_m"]["acceleration_relaunch"], 0)


    def test_interval_centered_brake_majority_classifies_strong_braking(self):
        rows = [sample(t, speed_kmh=250 - 90*t, brake_pct=100)
                for t in (0, .25, .5, .75, 1, 1.25, 1.5)]
        result = classify_six_features(rows)
        self.assertGreater(result["feature_distance_m"]["strong_braking"], 0)


    def test_overlapping_post_corner_windows_are_not_arbitrarily_assigned(self):
        rows = [sample(t, speed_kmh=100 + 7.2*t, throttle_pct=100,
                       post_corner_zone="both")
                for t in (0, .25, .5, .75, 1, 1.25, 1.5)]
        result = classify_six_features(rows)
        self.assertGreater(result["ambiguous_overlap_distance_m"], 0)
        self.assertEqual(result["feature_distance_m"]["acceleration_out_corner"], 0)
        self.assertEqual(result["feature_distance_m"]["acceleration_relaunch"], 0)

    def test_does_not_claim_historical_reproduction(self):
        rows = [sample(t) for t in (0, .25, .5, .75, 1, 1.25, 1.5)]
        self.assertEqual(classify_six_features(rows)["historical_reproduction_status"], "NOT_YET_REPRODUCED")


if __name__ == "__main__":
    unittest.main()
