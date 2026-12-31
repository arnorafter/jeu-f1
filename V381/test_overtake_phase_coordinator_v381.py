"""Tests for V381 explicit four-phase overtake coordination."""
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377, LateralTargetV377
from V381.overtake_phase_coordinator_v381 import (
    OvertakePhaseWindowV381, OvertakePlanV381, build_overtake_target_run_v381,
)
from V380.continuous_lateral_motion_v380 import track_lateral_solution_v380


def fixture():
    ids = [f"C{i:02d}" for i in range(18)]
    rows = {cid: tuple(LateralMotionSampleV377(t, 100 + t, 120, 0.0) for t in range(41))
            for cid in ids}
    source = LateralMotionRunV377(5000.0, rows)
    phases = (
        OvertakePhaseWindowV381("approach", 0, 10),
        OvertakePhaseWindowV381("side_by_side", 10, 20),
        OvertakePhaseWindowV381("exit", 20, 30),
        OvertakePhaseWindowV381("return", 30, 40),
    )
    targets = {
        "C00": (LateralTargetV377(0, 0), LateralTargetV377(10, -1.0),
                LateralTargetV377(20, -1.0), LateralTargetV377(30, -0.5),
                LateralTargetV377(40, 0)),
        "C01": (LateralTargetV377(0, 0), LateralTargetV377(10, 1.0),
                LateralTargetV377(20, 1.0), LateralTargetV377(30, 0.5),
                LateralTargetV377(40, 0)),
    }
    return source, OvertakePlanV381("C00", "C01", phases, targets)


class V381Tests(unittest.TestCase):
    def test_builds_full_four_phase_target_run(self):
        source, plan = fixture()
        result = build_overtake_target_run_v381(source, plan)
        self.assertEqual(result.provenance, "EXPLICIT_OVERTAKE_PHASE_TARGETS")
        self.assertEqual(len(result.run.samples_by_car), 18)
        self.assertAlmostEqual(result.run.samples_by_car["C00"][10].lateral_offset_m, -1.0)
        self.assertAlmostEqual(result.run.samples_by_car["C01"][10].lateral_offset_m, 1.0)
        self.assertAlmostEqual(result.run.samples_by_car["C00"][-1].lateral_offset_m, 0.0)
        self.assertAlmostEqual(result.run.samples_by_car["C01"][-1].lateral_offset_m, 0.0)

    def test_preserves_other_sixteen_streams(self):
        source, plan = fixture()
        result = build_overtake_target_run_v381(source, plan)
        self.assertEqual(result.run.samples_by_car["C17"], source.samples_by_car["C17"])

    def test_rejects_missing_or_reordered_phase(self):
        source, plan = fixture()
        bad = OvertakePlanV381(plan.attacker_id, plan.defender_id, plan.phases[1:] + plan.phases[:1],
                               plan.lateral_targets_by_car)
        with self.assertRaises(ValueError):
            build_overtake_target_run_v381(source, bad)

    def test_rejects_non_contiguous_phases(self):
        source, plan = fixture()
        bad_phases = (plan.phases[0], OvertakePhaseWindowV381("side_by_side", 11, 20),
                      *plan.phases[2:])
        with self.assertRaises(ValueError):
            build_overtake_target_run_v381(source, OvertakePlanV381(
                plan.attacker_id, plan.defender_id, bad_phases, plan.lateral_targets_by_car))

    def test_v381_targets_feed_v380_tracking(self):
        source, plan = fixture()
        target = build_overtake_target_run_v381(source, plan)
        ids = set(source.samples_by_car)
        tracked = track_lateral_solution_v380(
            source, target.run,
            max_lateral_speed_mps_by_car={cid: 2.0 for cid in ids},
            max_lateral_accel_mps2_by_car={cid: 1.0 for cid in ids},
        )
        self.assertEqual(set(tracked.run.samples_by_car), ids)
        self.assertLessEqual(tracked.max_tracking_error_m, 1.0)


if __name__ == "__main__":
    unittest.main()
