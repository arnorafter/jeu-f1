"""Regression tests for the V228 physical vehicle characteristics register."""
import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS
from V228.f1_vehicle_physical_characteristics_register_v228 import (
    ALL_PHYSICAL_FIELDS, FORCE_FIELDS, MOTION_FIELDS,
    build_vehicle_physical_register_v228,
)


class VehiclePhysicalRegisterV228Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_vehicle_physical_register_v228()
        cls.cars = cls.report["cars"]

    def test_exact_18_car_six_team_grid(self):
        self.assertEqual(self.report["car_count"], 18)
        self.assertEqual(len({car["car_id"] for car in self.cars}), 18)
        self.assertEqual({team: sum(car["team"] == team for car in self.cars)
                          for team in OFFICIAL_TEAMS}, {team: 3 for team in OFFICIAL_TEAMS})

    def test_known_static_values_are_carried_forward_exactly(self):
        for car in self.cars:
            known = car["known_static_characteristics"]
            self.assertEqual(len(known["engine_ratings"]), 4)
            self.assertEqual(len(known["chassis_ratings"]), 6)
            self.assertEqual(len(known["static_potential_s_per_lap_by_gp"]), 18)
            self.assertEqual(known["scope"],
                             "STATIC_ENGINE_CHASSIS_RATINGS_AND_LAP_POTENTIAL_ONLY")

    def test_no_physical_value_is_fabricated(self):
        for car in self.cars:
            self.assertEqual(set(car["physical_characteristics"]), set(ALL_PHYSICAL_FIELDS))
            self.assertTrue(all(value is None for value in car["physical_characteristics"].values()))
            self.assertEqual(car["missing_physical_fields"], list(ALL_PHYSICAL_FIELDS))
            self.assertEqual(car["status"], "WAITING_FOR_TRACEABLE_PHYSICAL_DATA")

    def test_motion_and_force_input_sets_are_complete_and_distinct(self):
        self.assertEqual(len(MOTION_FIELDS), 4)
        self.assertEqual(len(FORCE_FIELDS), 9)
        self.assertEqual(set(MOTION_FIELDS) | set(FORCE_FIELDS), set(ALL_PHYSICAL_FIELDS))
        self.assertTrue(set(MOTION_FIELDS).isdisjoint(FORCE_FIELDS))

    def test_governance_keeps_frozen_values(self):
        governance = self.report["governance"]
        self.assertFalse(governance["frozen_v120_values_changed"])
        self.assertFalse(governance["driver_ratings_changed"])
        self.assertFalse(governance["sporting_rules_changed"])
        self.assertFalse(governance["historical_versions_overwritten"])


if __name__ == "__main__":
    unittest.main()
