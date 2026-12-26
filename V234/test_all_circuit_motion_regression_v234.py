"""V234 — regression of the physical motion pipeline on all 18 circuits.

The vehicle dynamics are deliberately synthetic test fixtures. These tests
validate wiring, coverage and output integrity, not real-car calibration.
"""
import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V224.f1_vehicle_input_contract_v224 import build_vehicle_input_contract_v224
from V227.f1_official_physical_session_v227 import (
    simulate_official_physical_session_v227,
)


def synthetic_dynamics():
    contract = build_vehicle_input_contract_v224()
    return {
        car["car_id"]: {
            "max_accel_mps2": 5.0,
            "max_brake_mps2": 10.0,
            "max_speed_kmh": 320.0,
            "response_s": 0.35,
            "initial_speed_kmh": 100.0,
            "initial_distance_m": 0.0,
            "lateral_error_m": 0.5,
        }
        for car in contract["cars"]
    }


class AllCircuitMotionRegressionV234Tests(unittest.TestCase):
    def test_every_official_circuit_runs_all_18_cars_through_motion_bridge(self):
        dynamics = synthetic_dynamics()
        self.assertEqual(len(OFFICIAL_GPS), 18)
        seen = []
        for gp in OFFICIAL_GPS:
            with self.subTest(grand_prix=gp):
                result = simulate_official_physical_session_v227(
                    gp,
                    dynamics,
                    duration_s=0.1,
                    dt_s=0.05,
                    allow_provisional_track_profile=True,
                )
                self.assertEqual(result.circuit, gp)
                self.assertEqual(len(result.car_ids), 18)
                self.assertEqual(len(result.motion_run.frames), 3)
                self.assertTrue(all(len(frame.vehicles) == 18 for frame in result.motion_run.frames))
                self.assertEqual(len(result.v92_samples), 3 * 18)
                self.assertEqual({row.car_id for row in result.v92_samples}, set(result.car_ids))
                self.assertEqual(result.provenance, "SIMULATION_GENERATED")
                self.assertEqual(result.track_calibration_status, "PROVISIONAL_EXPLORATORY_ONLY")
                seen.append(result.circuit)
        self.assertEqual(tuple(seen), OFFICIAL_GPS)

    def test_does_not_allow_provisional_track_data_without_explicit_opt_in(self):
        with self.assertRaisesRegex(ValueError, "provisional"):
            simulate_official_physical_session_v227(
                OFFICIAL_GPS[0],
                synthetic_dynamics(),
                duration_s=0.1,
            )

    def test_requires_exactly_18_explicit_vehicle_inputs(self):
        dynamics = synthetic_dynamics()
        dynamics.pop(next(iter(dynamics)))
        with self.assertRaisesRegex(ValueError, "exactly"):
            simulate_official_physical_session_v227(
                OFFICIAL_GPS[0],
                dynamics,
                duration_s=0.1,
                allow_provisional_track_profile=True,
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
