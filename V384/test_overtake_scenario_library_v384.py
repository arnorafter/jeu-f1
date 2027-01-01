import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V381.overtake_phase_coordinator_v381 import build_overtake_target_run_v381
from V384.overtake_scenario_library_v384 import (
    SCENARIOS_V384, build_overtake_scenario_plan_v384,
    get_overtake_scenario_v384,
)


class OvertakeScenarioLibraryV384Tests(unittest.TestCase):
    def make_source(self, unsynchronized=False):
        rows = {}
        for index in range(18):
            cid = f"C{index:02d}"
            count = 4 if unsynchronized and cid == "C17" else 5
            rows[cid] = tuple(
                LateralMotionSampleV377(float(t), 100.0 + index * 30 + t * 5,
                                        180.0, 0.0)
                for t in range(count)
            )
        return LateralMotionRunV377(1000.0, rows)

    def test_seven_representative_scenarios_are_available(self):
        self.assertEqual(
            {s.scenario_id for s in SCENARIOS_V384},
            {"inside_pass", "outside_pass", "inside_pass_clearance", "inside_pass_wide_clearance", "outside_pass_clearance", "side_by_side", "aborted_attempt"},
        )

    def test_every_scenario_builds_a_v381_compatible_plan(self):
        source = self.make_source()
        for scenario in SCENARIOS_V384:
            with self.subTest(scenario=scenario.scenario_id):
                plan = build_overtake_scenario_plan_v384(
                    source, scenario_id=scenario.scenario_id,
                    attacker_id="C00", defender_id="C01",
                )
                target_run = build_overtake_target_run_v381(source, plan)
                self.assertEqual(target_run.attacker_id, "C00")
                self.assertEqual(target_run.defender_id, "C01")
                self.assertEqual(len(target_run.phases), 4)
                self.assertEqual(len(target_run.run.samples_by_car), 18)

    def test_inside_and_outside_use_opposite_lateral_directions(self):
        inside = get_overtake_scenario_v384("inside_pass")
        outside = get_overtake_scenario_v384("outside_pass")
        self.assertLess(inside.attacker_offsets_m[1], 0)
        self.assertGreater(outside.attacker_offsets_m[1], 0)

    def test_side_by_side_profile_holds_lateral_offset_longer(self):
        scenario = get_overtake_scenario_v384("side_by_side")
        self.assertEqual(scenario.attacker_offsets_m[1:4], (-2.0, -2.0, -2.0))


    def test_clearance_variants_have_wider_lateral_separation(self):
        inside = get_overtake_scenario_v384("inside_pass_clearance")
        outside = get_overtake_scenario_v384("outside_pass_clearance")
        self.assertEqual(inside.attacker_offsets_m[1:3], (-3.0, -3.0))
        self.assertEqual(outside.attacker_offsets_m[1:3], (3.0, 3.0))

    def test_unknown_scenario_and_invalid_participants_are_rejected(self):
        source = self.make_source()
        with self.assertRaises(ValueError):
            get_overtake_scenario_v384("not_a_scenario")
        with self.assertRaises(ValueError):
            build_overtake_scenario_plan_v384(
                source, scenario_id="inside_pass",
                attacker_id="C00", defender_id="C00",
            )

    def test_unsynchronized_streams_are_rejected(self):
        with self.assertRaises(ValueError):
            build_overtake_scenario_plan_v384(
                self.make_source(unsynchronized=True),
                scenario_id="inside_pass", attacker_id="C00", defender_id="C01",
            )


if __name__ == "__main__":
    unittest.main()
