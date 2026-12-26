"""V229 regression tests: all circuits, plausible speeds and wing logic."""
import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V229.f1_realistic_circuit_setup_speed_envelopes_v229 import (
    build_all_realistic_circuit_profiles_v229,
    build_realistic_circuit_setup_speed_profile_v229,
    build_v229_readiness_report,
)


class RealisticCircuitSetupSpeedV229Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profiles = build_all_realistic_circuit_profiles_v229()
        cls.by_gp = {p["gp"]: p for p in cls.profiles}

    def test_all_18_circuits_are_present_in_official_order(self):
        self.assertEqual(tuple(p["gp"] for p in self.profiles), OFFICIAL_GPS)

    def test_top_speeds_stay_in_plausible_f1_range(self):
        for profile in self.profiles:
            low, high = profile["speed_targets_kmh"]["maximum_on_straight_no_drs_no_tow"]
            self.assertGreaterEqual(low, 290)
            self.assertLessEqual(high, 360)
            self.assertLess(low, high)

    def test_monza_gets_low_wing_and_zandvoort_high_wing(self):
        monza = self.by_gp["Monza"]["recommended_setup"]
        zandvoort = self.by_gp["Zandvoort"]["recommended_setup"]
        self.assertLessEqual(monza["aileron_arriere_charge_1_10"], 5)
        self.assertGreaterEqual(zandvoort["aileron_arriere_charge_1_10"], 8)

    def test_speed_ranges_are_ordered_by_corner_type(self):
        for profile in self.profiles:
            speed = profile["speed_targets_kmh"]
            slow = speed["slow_corner_reference"]
            medium = speed["medium_corner_reference"]
            fast = speed["fast_corner_reference"]
            self.assertLess(slow[0], medium[0])
            self.assertLess(medium[0], fast[0])
            self.assertLess(slow[1], medium[1])
            self.assertLess(medium[1], fast[1])

    def test_empirical_status_is_not_overstated(self):
        report = build_v229_readiness_report()
        self.assertEqual(report["circuit_count"], 18)
        self.assertEqual(report["empirical_speed_calibration"], "NOT_YET_AVAILABLE")
        self.assertFalse(report["frozen_rules_modified"])

    def test_unknown_circuit_is_rejected(self):
        with self.assertRaises(ValueError):
            build_realistic_circuit_setup_speed_profile_v229("Circuit inventé")


if __name__ == "__main__":
    unittest.main()
