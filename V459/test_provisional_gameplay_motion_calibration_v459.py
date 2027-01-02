import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V459.provisional_gameplay_motion_calibration_v459 import (
    PROVENANCE,
    build_provisional_car_dynamics_v459,
    build_provisional_motion_readiness_v459,
)
from V161.f1_time_step_motion_engine_v161 import CarDynamicsV161, simulate_motion_v161
from V223.f1_circuit_motion_profile_adapter_v223 import build_all_circuit_motion_profiles_v223


class ProvisionalGameplayMotionCalibrationV459Tests(unittest.TestCase):
    def test_all_18_cars_receive_validated_bounded_dynamics(self):
        rows = build_provisional_car_dynamics_v459()
        self.assertEqual(len(rows), 18)
        self.assertEqual({row["team"] for row in rows.values()}, set(OFFICIAL_TEAMS))
        for car_id, row in rows.items():
            self.assertEqual(row["provenance"], PROVENANCE)
            CarDynamicsV161(car_id=car_id, **{
                key: row[key] for key in (
                    "max_accel_mps2", "max_brake_mps2", "max_speed_kmh",
                    "response_s", "initial_speed_kmh", "initial_distance_m",
                    "lateral_error_m",
                )
            }).validate()
            self.assertTrue(4.5 <= row["max_accel_mps2"] <= 5.5)
            self.assertTrue(9.0 <= row["max_brake_mps2"] <= 11.0)
            self.assertTrue(310.0 <= row["max_speed_kmh"] <= 330.0)
            self.assertTrue(0.30 <= row["response_s"] <= 0.40)

    def test_v161_runs_all_18_cars_on_each_of_the_18_circuit_profiles(self):
        rows = build_provisional_car_dynamics_v459()
        cars = [
            CarDynamicsV161(car_id=car_id, **{
                key: row[key] for key in (
                    "max_accel_mps2", "max_brake_mps2", "max_speed_kmh",
                    "response_s", "initial_speed_kmh", "initial_distance_m",
                    "lateral_error_m",
                )
            })
            for car_id, row in rows.items()
        ]
        profiles = build_all_circuit_motion_profiles_v223()
        self.assertEqual(len(profiles), 18)
        for profile in profiles:
            with self.subTest(gp=profile.gp):
                run = simulate_motion_v161(
                    profile.track, cars, duration_s=0.5, dt_s=0.05
                )
                self.assertEqual(len(run.frames), 11)
                self.assertEqual(len(run.frames[0].vehicles), 18)
                self.assertEqual(run.provenance, "SIMULATION_GENERATED")
                self.assertTrue(all(
                    state.distance_m >= 0 and state.speed_kmh >= 0
                    for frame in run.frames for state in frame.vehicles.values()
                ))

    def test_readiness_covers_all_18_circuits_without_promoting_production(self):
        report = build_provisional_motion_readiness_v459()
        self.assertEqual(report["car_count"], 18)
        self.assertEqual(report["team_count"], 6)
        self.assertEqual(report["circuit_count"], 18)
        self.assertFalse(report["production_duel_ready"])
        self.assertFalse(report["v120_frozen_ratings_changed"])
        self.assertFalse(report["sporting_rules_changed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
