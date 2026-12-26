"""Regression tests for the V224 official vehicle input contract."""
import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V224.f1_vehicle_input_contract_v224 import (
    MISSING_PHYSICAL_INPUTS,
    PROVENANCE,
    build_vehicle_input_contract_v224,
)


class VehicleInputContractV224Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.contract = build_vehicle_input_contract_v224()
        cls.cars = cls.contract["cars"]

    def test_exact_official_grid_and_team_distribution(self):
        self.assertEqual(self.contract["car_count"], 18)
        self.assertEqual(len(self.cars), 18)
        self.assertEqual(len({car["car_id"] for car in self.cars}), 18)
        self.assertEqual(
            {team: sum(car["team"] == team for car in self.cars)
             for team in OFFICIAL_TEAMS},
            {team: 3 for team in OFFICIAL_TEAMS},
        )

    def test_all_twelve_validated_driver_attributes_are_preserved(self):
        for car in self.cars:
            self.assertEqual(len(car["driver_attributes"]), 12)
            self.assertTrue(all(60 <= score <= 100
                                for score in car["driver_attributes"].values()))

    def test_frozen_static_vehicle_reference_covers_all_grands_prix(self):
        for car in self.cars:
            reference = car["static_vehicle_reference"]
            self.assertEqual(set(reference["potential_by_gp"]), set(OFFICIAL_GPS))
            self.assertEqual(reference["scope"], "static_engine_and_chassis_only")
            self.assertEqual(reference["source"],
                             "V120_frozen_approved_workbook_transcription")

    def test_no_physical_dynamics_are_fabricated(self):
        self.assertEqual(tuple(MISSING_PHYSICAL_INPUTS), (
            "max_accel_mps2", "max_brake_mps2", "max_speed_kmh"
        ))
        self.assertEqual(self.contract["physical_motion_status"], "NOT_READY")
        for car in self.cars:
            self.assertIsNone(car["motion_dynamics"])
            self.assertEqual(car["missing_physical_inputs"],
                             list(MISSING_PHYSICAL_INPUTS))
            self.assertEqual(car["motion_readiness"],
                             "NOT_READY_MISSING_PHYSICAL_CALIBRATION")

    def test_provenance_and_governance_are_explicit(self):
        self.assertEqual(self.contract["provenance"], PROVENANCE)
        self.assertEqual(self.contract["team_count"], 6)
        self.assertEqual(self.contract["grand_prix_count"], 18)
        self.assertTrue(any("not physical" in item.lower()
                            for item in self.contract["limitations"]))


if __name__ == "__main__":
    unittest.main()
