"""V90 integration tests: V86 race-result snapshots through the V87 controller."""
from dataclasses import dataclass
import unittest

from f1_safety_car_control_v87 import SCPhase
from f1_race_control_session_v90 import RaceControlSessionV90


@dataclass(frozen=True)
class Standing:
    lap: int
    position: int
    car_id: str
    elapsed_s: float


@dataclass(frozen=True)
class Result:
    lap_standings: tuple


def make_result():
    rows = []
    for lap in range(1, 4):
        for pos in range(1, 19):
            rows.append(Standing(lap, pos, f"car-{pos:02d}", lap * 90.0 + pos * 0.1))
    return Result(tuple(rows))


class V90SessionTests(unittest.TestCase):
    def setUp(self):
        self.result = make_result()
        self.session = RaceControlSessionV90()

    def test_snapshot_requires_full_18_car_field(self):
        with self.assertRaises(ValueError):
            self.session.snapshot(Result(self.result.lap_standings[:17]), 1)

    def test_snapshot_requires_valid_lap(self):
        with self.assertRaises(ValueError):
            self.session.snapshot(self.result, 0)

    def test_deploy_and_queue_from_v86_result(self):
        deployed = self.session.deploy(self.result, 1)
        self.assertEqual(deployed.phase, SCPhase.DEPLOYED)
        queued = self.session.form_queue(self.result, 2)
        self.assertEqual(queued.phase, SCPhase.QUEUED)
        self.assertEqual(queued.queued_count, 18)

    def test_call_in_and_restart(self):
        self.session.deploy(self.result, 1)
        self.session.form_queue(self.result, 2)
        called = self.session.call_in(self.result, 2)
        self.assertEqual(called.phase, SCPhase.SC_IN_THIS_LAP)
        restarted = self.session.restart(self.result, 3)
        self.assertEqual(restarted.phase, SCPhase.RESTARTED)
        self.assertTrue(restarted.overtaking_allowed)

    def test_missing_lap_snapshot_rejected(self):
        with self.assertRaises(ValueError):
            self.session.snapshot(self.result, 99)


if __name__ == "__main__":
    unittest.main()
