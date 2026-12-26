"""Regression tests for the read-only V222 source-readiness audit."""
import unittest
from pathlib import Path

from V222.f1_physical_input_readiness_audit_v222 import build_readiness_audit


class PhysicalInputReadinessAuditTests(unittest.TestCase):
    def setUp(self):
        self.audit = build_readiness_audit(Path(__file__).resolve().parents[1])

    def test_game_roster_is_exactly_18_drivers_on_six_teams(self):
        roster = self.audit["game_roster"]
        self.assertEqual(roster["team_count"], 6)
        self.assertEqual(roster["driver_count"], 18)
        self.assertEqual(roster["expected_driver_count"], 18)

    def test_six_direct_driver_scores_remain_missing_not_inferred(self):
        roster = self.audit["game_roster"]
        self.assertFalse(roster["six_direct_driver_scores_available"])
        self.assertEqual(roster["driver_score_status"], "MISSING_VALIDATED_SOURCE")

    def test_all_18_championship_circuits_are_accounted_for(self):
        circuits = self.audit["circuits"]
        self.assertEqual(circuits["championship_count"], 18)
        self.assertEqual(circuits["geometry_candidate_count"], 18)
        self.assertEqual(circuits["measured_centerline_count"], 12)
        self.assertEqual(circuits["race_sim_ready_count"], 0)

    def test_telemetry_coverage_is_not_misreported_as_race_readiness(self):
        circuits = self.audit["circuits"]
        self.assertEqual(circuits["continuous_telemetry_count"], 13)
        self.assertEqual(circuits["aggregate_only_telemetry_count"], 3)
        self.assertEqual(circuits["no_telemetry_count"], 2)
        self.assertEqual(circuits["race_sim_ready_count"], 0)

    def test_missing_force_inputs_are_reported_without_inference(self):
        dynamics = self.audit["vehicle_dynamics"]
        self.assertEqual(dynamics["missing_force_input_count"], 9)
        self.assertIn("wheel_torque_nm", dynamics["missing_force_inputs"])
        self.assertIn("tyre_friction_coefficient", dynamics["missing_force_inputs"])
        self.assertEqual(
            dynamics["status"], "NOT_READY_FOR_EMPIRICAL_FORCE_COUPLING"
        )

    def test_motion_solver_is_not_claimed_as_fully_calibrated(self):
        motion = self.audit["motion_engine"]
        self.assertTrue(motion["requires_per_car_acceleration_braking_and_speed_limits"])
        self.assertTrue(motion["requires_circuit_speed_profile"])
        self.assertFalse(motion["validated_complete_18_circuit_speed_profiles"])
        self.assertEqual(motion["status"], "PARAMETERIZED_SOLVER_ONLY")


if __name__ == "__main__":
    unittest.main()
