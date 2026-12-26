"""V231 tests for measured reference overlay across the official calendar."""
import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V231.f1_empirical_circuit_reference_integration_v231 import (
    build_empirical_circuit_reference_v231, build_v231_readiness_report,
)


class EmpiricalCircuitReferenceV231Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profiles = build_empirical_circuit_reference_v231()
        cls.by_gp = {row["gp"]: row for row in cls.profiles}

    def test_all_18_circuits_remain_present_in_calendar_order(self):
        self.assertEqual(tuple(row["gp"] for row in self.profiles), OFFICIAL_GPS)

    def test_seven_measured_circuits_have_six_features_each(self):
        measured = [row for row in self.profiles if row["measured_2024_corner_reference"]["available"]]
        self.assertEqual(len(measured), 7)
        self.assertTrue(all(len(row["measured_2024_corner_reference"]["features"]) == 6
                            for row in measured))

    def test_monza_and_australia_fia_speed_traps_are_not_mislabeled_as_no_drs(self):
        monza = self.by_gp["Monza"]["fia_race_speed_trap_reference"]
        australia = self.by_gp["Australia"]["fia_race_speed_trap_reference"]
        self.assertEqual(monza["speed_trap_kmh"], 357.1)
        self.assertEqual(australia["speed_trap_kmh"], 326.8)
        self.assertIn("not a controlled terminal-speed", monza["interpretation"])

    def test_measured_corner_speeds_are_not_promoted_to_car_specific_values(self):
        monza = self.by_gp["Monza"]["measured_2024_corner_reference"]
        self.assertEqual(monza["status"], "MEASURED_2024_REFERENCE_NOT_GAME_CAR_SPEC")
        self.assertGreater(monza["features"]["fast_corner"]["mean_speed_kmh"], 200)
        self.assertLess(monza["features"]["slow_corner"]["mean_speed_kmh"],
                        monza["features"]["fast_corner"]["mean_speed_kmh"])

    def test_missing_circuit_telemetry_is_explicit(self):
        missing = [row for row in self.profiles
                   if not row["measured_2024_corner_reference"]["available"]]
        self.assertEqual(len(missing), 11)
        self.assertTrue(all(row["measured_2024_corner_reference"]["features"] == {}
                            for row in missing))

    def test_readiness_does_not_claim_team_physics_calibrated(self):
        report = build_v231_readiness_report()
        self.assertEqual(report["circuits_with_measured_corner_telemetry"], 7)
        self.assertEqual(report["circuits_with_fia_race_speed_trap"], 2)
        self.assertEqual(report["measured_feature_count"], 42)
        self.assertEqual(report["per_team_physical_calibration"],
                         "NOT_READY_PROPRIETARY_INPUTS_MISSING")
        self.assertFalse(report["v229_setup_rules_changed"])
        self.assertFalse(report["frozen_v120_ratings_changed"])


if __name__ == "__main__":
    unittest.main()
