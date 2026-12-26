"""V232 regression tests for all 18 car powertrain dossiers."""
import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS
from V232.f1_car_powertrain_evidence_register_v232 import (
    build_car_powertrain_evidence_register_v232,
)


class CarPowertrainEvidenceRegisterV232Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_car_powertrain_evidence_register_v232()
        cls.cars = cls.report["cars"]

    def test_exactly_18_cars_and_three_per_team(self):
        self.assertEqual(self.report["car_count"], 18)
        self.assertEqual(set(self.report["cars_per_team"]), set(OFFICIAL_TEAMS))
        self.assertTrue(all(self.report["cars_per_team"][team] == 3 for team in OFFICIAL_TEAMS))

    def test_all_validated_engine_suppliers_are_present(self):
        self.assertEqual(
            {car["powertrain"]["supplier"] for car in self.cars},
            {"Ferrari", "Honda", "Mercedes", "Renault"},
        )

    def test_all_18_cars_retain_v120_game_ratings(self):
        self.assertEqual(self.report["cars_with_traceable_frozen_game_ratings"], 18)
        for car in self.cars:
            self.assertEqual(
                car["powertrain"]["rating_units"],
                "GAME_RATING_POINTS_NOT_PHYSICAL_UNITS",
            )
            self.assertEqual(
                set(car["powertrain"]["frozen_game_ratings"]),
                {"power", "torque", "energy_efficiency", "exploitability"},
            )
            self.assertEqual(
                set(car["chassis"]["frozen_game_ratings"]),
                {"aerodynamics", "balance", "fast_corners", "slow_corners", "braking", "traction"},
            )

    def test_no_physical_powertrain_or_aero_values_are_fabricated(self):
        for car in self.cars:
            self.assertIsNone(car["powertrain"]["actual_power_kw"])
            self.assertIsNone(car["powertrain"]["actual_torque_nm"])
            self.assertIsNone(car["powertrain"]["rpm_power_curve"])
            self.assertIsNone(car["powertrain"]["gear_ratios"])
            self.assertIsNone(car["chassis"]["drag_area_m2"])
            self.assertIsNone(car["chassis"]["downforce_map"])
            self.assertIsNone(car["chassis"]["dry_mass_kg"])

    def test_2024_regulations_are_comparison_only(self):
        for car in self.cars:
            ref = car["reference_regulation_2024"]
            self.assertEqual(
                ref["status"],
                "COMPARISON_ONLY_NOT_ASSIGNED_TO_THIS_MULTI_ERA_CAR",
            )
            self.assertEqual(ref["ice_displacement_l"], 1.6)
            self.assertEqual(ref["ice_cylinders"], 6)
            self.assertEqual(ref["max_mguk_power_kw"], 120)

    def test_frozen_values_and_assignments_are_untouched(self):
        self.assertFalse(self.report["governance"]["v120_ratings_changed"])
        self.assertFalse(self.report["governance"]["v120_engine_assignments_changed"])
        self.assertFalse(self.report["governance"]["sporting_rules_changed"])
        self.assertEqual(self.report["cars_with_verified_team_specific_physical_power_data"], 0)


if __name__ == "__main__":
    unittest.main()
