import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V385.overtake_scenario_runner_v385 import run_overtake_scenario_v385


CAR_IDS = tuple(f"C{i:02d}" for i in range(18))
TIMES = (0.0, 2.0, 4.0, 6.0, 8.0)


class OvertakeScenarioRunnerV385Tests(unittest.TestCase):
    def make_source(self, scenario_id):
        longitudinal = {
            "inside_pass": ([92, 106, 120, 136, 150], [100, 110, 120, 130, 140]),
            "outside_pass": ([92, 106, 120, 136, 150], [100, 110, 120, 130, 140]),
            "side_by_side": ([92, 106, 117, 127, 137], [100, 110, 120, 130, 140]),
            "aborted_attempt": ([92, 105, 115, 124, 132], [100, 110, 120, 130, 140]),
        }
        attacker, defender = longitudinal[scenario_id]
        rows = {}
        for index, cid in enumerate(CAR_IDS):
            if cid == "C00":
                distances = attacker
            elif cid == "C01":
                distances = defender
            else:
                distances = [300.0 + index * 50.0 + t * 5.0 for t in TIMES]
            rows[cid] = tuple(
                LateralMotionSampleV377(time, float(distance), 180.0, 0.0)
                for time, distance in zip(TIMES, distances)
            )
        return LateralMotionRunV377(5000.0, rows)

    def run_case(self, scenario_id):
        limits = {cid: 3.0 for cid in CAR_IDS}
        accelerations = {cid: 5.0 for cid in CAR_IDS}
        return run_overtake_scenario_v385(
            self.make_source(scenario_id),
            scenario_id=scenario_id,
            attacker_id="C00", defender_id="C01",
            max_lateral_speed_mps_by_car=limits,
            max_lateral_accel_mps2_by_car=accelerations,
            envelope_radius_m=0.75,
            initial_attacker_deficit_m=8.0,
            maximum_side_by_side_gap_m=4.1,
            required_exit_lead_m=4.0,
        )

    def test_inside_and_outside_passes_clear_longitudinal_and_envelope_audits(self):
        for scenario_id in ("inside_pass", "outside_pass"):
            with self.subTest(scenario=scenario_id):
                result = self.run_case(scenario_id)
                self.assertTrue(result.audit.longitudinal.passed)
                self.assertTrue(result.audit.envelope_clear)
                self.assertTrue(result.accepted)
                self.assertTrue(result.expected_outcome_matches)

    def test_side_by_side_is_not_misreported_as_a_completed_pass(self):
        result = self.run_case("side_by_side")
        self.assertFalse(result.audit.longitudinal.passed)
        self.assertTrue(result.audit.longitudinal.side_by_side_gap_ok)
        self.assertFalse(result.audit.longitudinal.exit_lead_ok)
        self.assertFalse(result.accepted)
        self.assertTrue(result.expected_outcome_matches)

    def test_aborted_attempt_fails_gap_and_exit_lead_without_envelope_overlap(self):
        result = self.run_case("aborted_attempt")
        self.assertFalse(result.audit.longitudinal.passed)
        self.assertFalse(result.audit.longitudinal.side_by_side_gap_ok)
        self.assertFalse(result.audit.longitudinal.exit_lead_ok)
        self.assertTrue(result.audit.envelope_clear)
        self.assertFalse(result.accepted)
        self.assertTrue(result.expected_outcome_matches)

    def test_all_scenarios_return_attacker_to_initial_lateral_offset(self):
        for scenario_id in ("inside_pass", "outside_pass", "side_by_side", "aborted_attempt"):
            with self.subTest(scenario=scenario_id):
                result = self.run_case(scenario_id)
                self.assertAlmostEqual(result.attacker_return_error_m, 0.0, places=9)
                self.assertAlmostEqual(result.defender_return_error_m, 0.0, places=9)
                self.assertEqual(result.tracked_run.run.samples_by_car["C00"][-1].lateral_offset_m, 0.0)

    def test_pipeline_reports_all_18_cars_and_153_pairs_per_timestamp(self):
        result = self.run_case("inside_pass")
        self.assertEqual(len(result.tracked_run.run.samples_by_car), 18)
        self.assertEqual(result.audit.envelope.checked_timestamps, len(TIMES))
        self.assertEqual(result.audit.envelope.checked_pairs_per_timestamp, 153)

    def test_invalid_dynamics_coverage_is_rejected_by_v380(self):
        limits = {cid: 3.0 for cid in CAR_IDS[:-1]}
        accelerations = {cid: 5.0 for cid in CAR_IDS}
        with self.assertRaises(ValueError):
            run_overtake_scenario_v385(
                self.make_source("inside_pass"),
                scenario_id="inside_pass", attacker_id="C00", defender_id="C01",
                max_lateral_speed_mps_by_car=limits,
                max_lateral_accel_mps2_by_car=accelerations,
                envelope_radius_m=0.75,
                initial_attacker_deficit_m=8.0,
                maximum_side_by_side_gap_m=4.1,
                required_exit_lead_m=4.0,
            )


if __name__ == "__main__":
    unittest.main()
