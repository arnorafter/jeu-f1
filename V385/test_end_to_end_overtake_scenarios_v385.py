"""V385 end-to-end tests across all four authored V384 scenarios."""
from __future__ import annotations

import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V384.overtake_scenario_library_v384 import SCENARIOS_V384
from V385.end_to_end_overtake_scenarios_v385 import run_overtake_scenario_v385


TIMES = (0.0, 2.0, 4.0, 6.0, 8.0)
PASS = (92.0, 106.0, 120.0, 136.0, 150.0)
DEFENDER = (100.0, 110.0, 120.0, 130.0, 140.0)
SIDE = (92.0, 106.0, 117.0, 127.0, 137.0)
ABORT = (92.0, 105.0, 115.0, 124.0, 132.0)


def make_source(attacker_distances):
    streams = {}
    for index in range(18):
        car_id = f"C{index:02d}"
        if car_id == "C00":
            distances = attacker_distances
            lateral = 0.0
        elif car_id == "C01":
            distances = DEFENDER
            lateral = 0.0
        else:
            distances = tuple(300.0 + index * 100.0 + 10.0 * t for t in TIMES)
            lateral = 20.0 + index * 4.0
        streams[car_id] = tuple(
            LateralMotionSampleV377(t, d, 180.0, lateral)
            for t, d in zip(TIMES, distances)
        )
    return LateralMotionRunV377(10000.0, streams)


class EndToEndOvertakeScenariosV385Tests(unittest.TestCase):
    def run_case(self, scenario_id, distances, expected_pass):
        source = make_source(distances)
        ids = set(source.samples_by_car)
        result = run_overtake_scenario_v385(
            source,
            scenario_id=scenario_id,
            attacker_id="C00",
            defender_id="C01",
            max_lateral_speed_mps_by_car={cid: 4.0 for cid in ids},
            max_lateral_accel_mps2_by_car={cid: 5.0 for cid in ids},
            envelope_radius_m=0.75,
            initial_attacker_deficit_m=8.0,
            maximum_side_by_side_gap_m=4.1,
            required_exit_lead_m=4.0,
        )
        self.assertEqual(result.audit.longitudinal.passed, expected_pass)
        self.assertEqual(result.accepted, expected_pass)
        self.assertTrue(result.audit.envelope_clear)
        self.assertEqual(result.audit.envelope.checked_pairs_per_timestamp, 153)
        self.assertEqual(result.audit.envelope.checked_timestamps, 5)
        self.assertLessEqual(result.attacker_return_error_m, 1e-9)
        self.assertLessEqual(result.defender_return_error_m, 1e-9)
        self.assertEqual(result.scenario.expected_longitudinal_pass, expected_pass)
        return result

    def test_inside_and_outside_pass(self):
        for scenario_id in ("inside_pass", "outside_pass"):
            with self.subTest(scenario=scenario_id):
                result = self.run_case(scenario_id, PASS, True)
                self.assertGreaterEqual(result.audit.longitudinal.exit_attacker_lead_m, 4.0)

    def test_prolonged_side_by_side_does_not_count_as_pass(self):
        result = self.run_case("side_by_side", SIDE, False)
        self.assertFalse(result.audit.longitudinal.exit_lead_ok)

    def test_aborted_attempt_does_not_count_as_pass(self):
        result = self.run_case("aborted_attempt", ABORT, False)
        self.assertFalse(result.audit.longitudinal.side_by_side_gap_ok)

    def test_library_has_four_executable_scenarios(self):
        self.assertEqual(len(SCENARIOS_V384), 4)


if __name__ == "__main__":
    unittest.main()
