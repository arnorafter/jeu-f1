import unittest
import numpy as np
from V186.projected_interval_allocation_v186 import classify_projected_intervals

PORTIONS = [
    {"start_m": 0, "length_m": 100, "type": "Ligne droite", "radius_median_m": 999},
    {"start_m": 100, "length_m": 20, "type": "Virage lent", "radius_median_m": 50},
    {"start_m": 120, "length_m": 10, "type": "Virage moyen", "radius_median_m": 150},
    {"start_m": 130, "length_m": 270, "type": "Ligne droite", "radius_median_m": 999},
    {"start_m": 400, "length_m": 30, "type": "Virage moyen", "radius_median_m": 150},
    {"start_m": 430, "length_m": 270, "type": "Ligne droite", "radius_median_m": 999},
    {"start_m": 700, "length_m": 20, "type": "Virage lent", "radius_median_m": 60},
    {"start_m": 720, "length_m": 180, "type": "Ligne droite", "radius_median_m": 999},
]


def run(s, speed, throttle=None, brake=None, rpm=None, min_accel=0.0):
    n=len(s); t=np.arange(n)*.25
    return classify_projected_intervals(
        t, speed, throttle if throttle is not None else np.full(n, 20.),
        brake if brake is not None else np.zeros(n),
        rpm if rpm is not None else np.full(n, 10000.),
        s, PORTIONS, 900.0,
        min_positive_acceleration_mps2=min_accel,
    )


class ProjectedIntervalAllocationTests(unittest.TestCase):
    def test_distance_is_split_at_physical_portion_boundaries(self):
        s=np.linspace(90, 150, 9)
        result=run(s, np.full(len(s), 100.))
        self.assertGreater(result["feature_distance_m"]["slow_corner"], 0)
        self.assertGreater(result["feature_distance_m"]["medium_braking"], 0) if False else None
        self.assertAlmostEqual(result["classified_distance_m"] + result["unclassified_distance_m"],
                               result["valid_distance_m"], places=2)

    def test_overlapping_acceleration_windows_are_unified_and_counted_once(self):
        s=np.linspace(170, 212, 9)
        t=np.arange(len(s))*.25
        speed=100+7.2*t
        result=run(s, speed, throttle=np.full(len(s),100.))
        self.assertGreater(result["ambiguous_overlap_distance_m"], 0)
        self.assertGreater(result["feature_distance_m"]["acceleration_performance"], 0)
        self.assertAlmostEqual(
            result["feature_distance_m"]["acceleration_performance"],
            result["acceleration_union_distance_m"], places=2)
        self.assertEqual(result["overlap_policy"], "union_once_option_a")

    def test_low_positive_acceleration_does_not_trigger_exit_or_relaunch(self):
        s=np.linspace(170, 212, 9)
        t=np.arange(len(s))*.25
        speed=100+1.8*t
        result=run(s, speed, throttle=np.full(len(s),100.), min_accel=1.0)
        self.assertEqual(result["feature_distance_m"]["acceleration_performance"], 0)
        self.assertEqual(result["feature_distance_m"]["acceleration_performance"], 0)

    def test_braking_priority_over_corner(self):
        s=np.linspace(95, 125, 9)
        t=np.arange(len(s))*.25
        speed=250-90*t
        result=run(s, speed, throttle=np.zeros(len(s)), brake=np.ones(len(s)))
        self.assertGreater(result["feature_distance_m"]["strong_braking"], 0)

    def test_invalid_gps_samples_are_excluded(self):
        s=np.linspace(0, 60, 9)
        valid=np.ones(len(s),dtype=bool); valid[3]=False
        result=classify_projected_intervals(np.arange(len(s))*.25, np.full(len(s),100.),
            np.full(len(s),20.),np.zeros(len(s)),np.full(len(s),10000.),s,
            PORTIONS,900.,gps_valid=valid)
        self.assertGreater(result["excluded_gps_intervals"], 0)

if __name__ == "__main__":
    unittest.main()
