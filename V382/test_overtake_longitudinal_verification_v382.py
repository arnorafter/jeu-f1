"""Tests for V382 measured longitudinal overtake outcome verification."""
import unittest

from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377
from V381.overtake_phase_coordinator_v381 import OvertakePhaseWindowV381
from V382.overtake_longitudinal_verification_v382 import verify_overtake_longitudinal_outcome_v382


PHASES = (
    OvertakePhaseWindowV381("approach", 0, 10),
    OvertakePhaseWindowV381("side_by_side", 10, 20),
    OvertakePhaseWindowV381("exit", 20, 30),
    OvertakePhaseWindowV381("return", 30, 40),
)


def make_run(attacker_distances):
    rows = {}
    for i in range(18):
        cid = f"C{i:02d}"
        distances = attacker_distances if cid == "C00" else tuple(100.0 + t for t in range(41))
        rows[cid] = tuple(
            LateralMotionSampleV377(float(t), float(distance), 120.0, 0.0)
            for t, distance in enumerate(distances)
        )
    return LateralMotionRunV377(10000.0, rows)


class V382Tests(unittest.TestCase):
    def verify(self, run, **overrides):
        args = dict(
            attacker_id="C00", defender_id="C01", phases=PHASES,
            initial_attacker_deficit_m=8.0,
            maximum_side_by_side_gap_m=3.0, required_exit_lead_m=2.0,
        )
        args.update(overrides)
        return verify_overtake_longitudinal_outcome_v382(run, **args)

    def test_confirms_pass_with_side_by_side_and_exit_clearance(self):
        attacker = tuple(100.0 + t + (0.0 if t <= 10 else min(12.0, (t - 10) * 1.2)) for t in range(41))
        result = self.verify(make_run(attacker))
        self.assertTrue(result.side_by_side_gap_ok)
        self.assertTrue(result.exit_lead_ok)
        self.assertTrue(result.passed)
        self.assertGreaterEqual(result.exit_attacker_lead_m, 2.0)

    def test_rejects_insufficient_exit_lead(self):
        attacker = tuple(100.0 + t + (0.0 if t <= 10 else min(4.0, (t - 10) * 0.4)) for t in range(41))
        result = self.verify(make_run(attacker))
        self.assertFalse(result.exit_lead_ok)
        self.assertFalse(result.passed)

    def test_rejects_excessive_side_by_side_gap(self):
        attacker = tuple(100.0 + t + (0.0 if t <= 10 else min(12.0, (t - 10) * 1.2)) for t in range(41))
        result = self.verify(make_run(attacker), maximum_side_by_side_gap_m=1.0)
        self.assertFalse(result.side_by_side_gap_ok)
        self.assertFalse(result.passed)

    def test_rejects_negative_threshold(self):
        with self.assertRaises(ValueError):
            self.verify(make_run(tuple(100.0 + t for t in range(41))),
                        required_exit_lead_m=-1.0)

    def test_rejects_unsynchronized_streams(self):
        run = make_run(tuple(100.0 + t for t in range(41)))
        rows = dict(run.samples_by_car)
        rows["C17"] = rows["C17"][:-1]
        bad = LateralMotionRunV377(run.circuit_length_m, rows)
        with self.assertRaises(ValueError):
            self.verify(bad)


if __name__ == "__main__":
    unittest.main()
