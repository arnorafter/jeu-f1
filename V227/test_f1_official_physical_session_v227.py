import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V224.f1_vehicle_input_contract_v224 import build_vehicle_input_contract_v224
from V227.f1_official_physical_session_v227 import (
    DYNAMICS_FIELDS,
    build_physical_session_readiness_v227,
    simulate_official_physical_session_v227,
)

def explicit_dynamics():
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

class OfficialPhysicalSessionV227Tests(unittest.TestCase):
    def test_explicit_opt_in_runs_all_18_through_v223_v161_v160_v92(self):
        dynamics = explicit_dynamics()
        session = simulate_official_physical_session_v227(
            OFFICIAL_GPS[4],
            dynamics,
            duration_s=0.5,
            dt_s=0.05,
            allow_provisional_track_profile=True,
        )
        self.assertEqual(len(session.car_ids), 18)
        self.assertEqual(len(session.motion_run.frames), 11)
        self.assertTrue(all(len(frame.vehicles) == 18 for frame in session.motion_run.frames))
        self.assertEqual(len(session.bridge_result.samples), 11 * 18)
        self.assertEqual(len(session.v92_samples), 11 * 18)
        self.assertEqual({row.car_id for row in session.v92_samples}, set(session.car_ids))
        self.assertEqual(session.provenance, "SIMULATION_GENERATED")
        self.assertEqual(session.track_calibration_status, "PROVISIONAL_EXPLORATORY_ONLY")

    def test_does_not_silently_enable_provisional_track_profile(self):
        with self.assertRaisesRegex(ValueError, "provisional"):
            simulate_official_physical_session_v227(
                OFFICIAL_GPS[4], explicit_dynamics(), duration_s=0.5
            )

    def test_requires_all_18_physical_dynamics_and_all_fields(self):
        dynamics = explicit_dynamics()
        dynamics.pop(next(iter(dynamics)))
        with self.assertRaisesRegex(ValueError, "exactly"):
            simulate_official_physical_session_v227(
                OFFICIAL_GPS[4], dynamics, duration_s=0.5,
                allow_provisional_track_profile=True,
            )
        dynamics = explicit_dynamics()
        first = next(iter(dynamics))
        dynamics[first].pop("max_brake_mps2")
        with self.assertRaisesRegex(ValueError, "missing"):
            simulate_official_physical_session_v227(
                OFFICIAL_GPS[4], dynamics, duration_s=0.5,
                allow_provisional_track_profile=True,
            )

    def test_readiness_report_keeps_real_calibration_gaps_visible(self):
        report = build_physical_session_readiness_v227()
        self.assertEqual(report["official_driver_count"], 18)
        self.assertEqual(report["official_team_count"], 6)
        self.assertEqual(report["official_circuit_count"], 18)
        self.assertEqual(tuple(report["vehicle_dynamics_required_per_driver"]), DYNAMICS_FIELDS)
        self.assertFalse(report["production_ready"])
        self.assertEqual(report["readiness_scope"], "V161_PHYSICAL_MOTION_SESSION_ONLY")
        self.assertFalse(report["physical_session_production_ready"])
        self.assertEqual(report["lap_based_season_status"], "READY_V91_V92_V103_STATIC_PATH")
        self.assertFalse(report["time_step_motion_required_for_lap_based_season"])
        self.assertTrue(report["motion_is_optional_for_lap_based_season"])
        self.assertEqual(
            report["lap_based_season_pipeline"],
            ["V117 season plans", "V225 official grid", "V91/V92/V103"],
        )
        self.assertFalse(report["frozen_rules_changed"])
        self.assertFalse(report["frozen_calibration_changed"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
