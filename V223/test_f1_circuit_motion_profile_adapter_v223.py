"""Tests for the 18-circuit geometry-to-motion adapter."""
import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V130.f1_circuit_base_chrono_v130 import load_base_chrono_reference_v130
from V132.f1_detailed_portion_chrono_v132 import load_detailed_portion_geometry_v132
from V161.f1_time_step_motion_engine_v161 import (
    CarDynamicsV161,
    simulate_motion_v161,
)
from V223.f1_circuit_motion_profile_adapter_v223 import (
    PROVENANCE,
    build_all_circuit_motion_profiles_v223,
    build_circuit_motion_profile_manifest_v223,
    build_circuit_motion_profile_v223,
)


class CircuitMotionProfileAdapterV223Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profiles = build_all_circuit_motion_profiles_v223()
        cls.by_gp = {profile.gp: profile for profile in cls.profiles}
        cls.geometry = load_detailed_portion_geometry_v132()
        cls.speeds = load_base_chrono_reference_v130()["method"][
            "segment_speed_reference_kmh"
        ]

    def test_all_18_official_circuits_are_present(self):
        self.assertEqual(len(self.profiles), 18)
        self.assertEqual(set(self.by_gp), set(OFFICIAL_GPS))
        self.assertIn("Hockenheim", self.by_gp)
        self.assertIn("Nürburgring", self.by_gp)

    def test_every_ordered_portion_becomes_one_speed_point(self):
        for gp, profile in self.by_gp.items():
            expected = self.geometry["portions_by_gp"][gp]
            self.assertEqual(profile.portion_count, len(expected))
            self.assertEqual(len(profile.track.points), len(expected))
            self.assertEqual(profile.provenance, PROVENANCE)
            self.assertAlmostEqual(
                profile.track.length,
                sum(row["length_m"] for row in expected),
                places=5,
            )

    def test_speed_values_are_only_the_existing_v130_references(self):
        approved_values = set(self.speeds.values())
        for profile in self.profiles:
            self.assertTrue(
                all(point.speed_limit_kmh in approved_values
                    for point in profile.track.points)
            )

    def test_portion_order_and_distance_progression_are_preserved(self):
        gp = "Abu Dhabi"
        expected = self.geometry["portions_by_gp"][gp]
        points = self.by_gp[gp].track.points
        distance = 0.0
        for source_row, point in zip(expected, points):
            self.assertAlmostEqual(point.distance_m, distance, places=5)
            distance += source_row["length_m"]

    def test_existing_low_quality_geometry_warning_is_retained(self):
        self.assertIsNotNone(self.by_gp["Imola"].geometry_quality_note)
        self.assertIsNotNone(self.by_gp["Abu Dhabi"].geometry_quality_note)

    def test_profile_runs_through_v161_for_all_18_test_vehicles(self):
        profile = self.by_gp["Hockenheim"]
        cars = [
            CarDynamicsV161(
                car_id=f"test-car-{index:02d}",
                max_accel_mps2=5.0,
                max_brake_mps2=10.0,
                max_speed_kmh=320.0,
                initial_speed_kmh=100.0,
            )
            for index in range(18)
        ]
        run = simulate_motion_v161(
            profile.track, cars, duration_s=0.5, dt_s=0.05
        )
        self.assertGreaterEqual(len(run.frames), 2)
        self.assertEqual(len(run.frames[0].vehicles), 18)
        self.assertEqual(run.provenance, "SIMULATION_GENERATED")

    def test_manifest_keeps_provisional_status_explicit(self):
        manifest = build_circuit_motion_profile_manifest_v223()
        self.assertEqual(manifest["profile_count"], 18)
        self.assertEqual(
            manifest["speed_reference_status"], "provisional_distribution_only"
        )
        self.assertTrue(all(
            row["provenance"] == PROVENANCE
            for row in manifest["circuits"]
        ))


if __name__ == "__main__":
    unittest.main()
