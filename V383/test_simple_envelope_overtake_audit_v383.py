import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V380.continuous_lateral_motion_v380 import ContinuousLateralRunV380
from V381.overtake_phase_coordinator_v381 import (
    OvertakePhaseWindowV381, OvertakeTargetRunV381,
)
from V383.simple_envelope_overtake_audit_v383 import (
    audit_simple_point_envelopes_v383, audit_complete_overtake_v383,
)


class SimpleEnvelopeOvertakeAuditV383Tests(unittest.TestCase):
    def make_run(self, conflict=False, fail_pass=False):
        ids = [f"C{i:02d}" for i in range(18)]
        rows = {}
        for index, cid in enumerate(ids):
            if cid == "C00":
                distances = (0.0, 5.0, 12.0, 20.0 if not fail_pass else 14.0)
                lateral = (0.0, 0.0 if conflict else 3.0,
                           0.0 if conflict else 3.0, 0.0)
            elif cid == "C01":
                distances = (4.0, 9.0, 16.0, 18.0)
                lateral = (0.0, 0.0, 0.0, 0.0)
            else:
                distances = (100.0 + index * 30, 105.0 + index * 30,
                             112.0 + index * 30, 120.0 + index * 30)
                lateral = (20.0, 20.0, 20.0, 20.0)
            rows[cid] = tuple(
                LateralMotionSampleV377(float(t), distances[t], 180.0, lateral[t])
                for t in range(4)
            )
        return LateralMotionRunV377(1000.0, rows)

    def make_inputs(self, conflict=False, fail_pass=False):
        run = self.make_run(conflict, fail_pass)
        phases = (
            OvertakePhaseWindowV381("approach", 0.0, 1.0),
            OvertakePhaseWindowV381("side_by_side", 1.0, 2.0),
            OvertakePhaseWindowV381("exit", 2.0, 3.0),
            OvertakePhaseWindowV381("return", 3.0, 4.0),
        )
        plan = OvertakeTargetRunV381(run, "C00", "C01", phases)
        tracked = ContinuousLateralRunV380(run, {}, 0.0)
        return tracked, plan

    def test_clean_pass_is_accepted(self):
        tracked, plan = self.make_inputs()
        result = audit_complete_overtake_v383(
            tracked, plan, envelope_radius_m=2.5,
            initial_attacker_deficit_m=4.0,
            maximum_side_by_side_gap_m=4.1,
            required_exit_lead_m=1.5,
        )
        self.assertTrue(result.longitudinal.passed)
        self.assertTrue(result.envelope_clear)
        self.assertTrue(result.accepted)

    def test_longitudinal_pass_with_geometric_conflict_is_not_accepted(self):
        tracked, plan = self.make_inputs(conflict=True)
        result = audit_complete_overtake_v383(
            tracked, plan, envelope_radius_m=2.5,
            initial_attacker_deficit_m=4.0,
            maximum_side_by_side_gap_m=4.1,
            required_exit_lead_m=1.5,
        )
        self.assertTrue(result.longitudinal.passed)
        self.assertFalse(result.envelope_clear)
        self.assertFalse(result.accepted)

    def test_failed_exit_lead_is_not_accepted(self):
        tracked, plan = self.make_inputs(fail_pass=True)
        result = audit_complete_overtake_v383(
            tracked, plan, envelope_radius_m=2.5,
            initial_attacker_deficit_m=4.0,
            maximum_side_by_side_gap_m=4.1,
            required_exit_lead_m=1.5,
        )
        self.assertFalse(result.longitudinal.passed)
        self.assertFalse(result.accepted)

    def test_all_18_cars_and_153_pairs_are_checked_per_timestamp(self):
        run = self.make_run()
        audit = audit_simple_point_envelopes_v383(run, envelope_radius_m=2.5)
        self.assertEqual(audit.checked_timestamps, 4)
        self.assertEqual(audit.checked_pairs_per_timestamp, 153)

    def test_invalid_radius_and_unsynchronized_streams_are_rejected(self):
        run = self.make_run()
        with self.assertRaises(ValueError):
            audit_simple_point_envelopes_v383(run, envelope_radius_m=0.0)
        rows = dict(run.samples_by_car)
        rows["C17"] = rows["C17"][:-1]
        broken = LateralMotionRunV377(run.circuit_length_m, rows)
        with self.assertRaises(ValueError):
            audit_simple_point_envelopes_v383(broken, envelope_radius_m=2.5)


if __name__ == "__main__":
    unittest.main()
