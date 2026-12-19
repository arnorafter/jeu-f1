"""Regression tests for the V89 V86/V87 Safety Car bridge."""
from dataclasses import dataclass
import unittest

from f1_safety_car_control_v87 import SCPhase
from f1_safety_car_v86_bridge_v89 import SafetyCarV86BridgeV89


@dataclass(frozen=True)
class Standing:
    lap: int
    car_id: str
    elapsed_s: float


def snapshot():
    # 18 cars, with three cars one lap behind the leader.
    return tuple(
        Standing(12 if i < 15 else 11, f"car-{i:02d}", 1000.0 + i * 2.0)
        for i in range(18)
    )


class V89BridgeTests(unittest.TestCase):
    def setUp(self):
        self.bridge = SafetyCarV86BridgeV89()
        self.rows = snapshot()
        self.bridge.deploy(self.rows)
        self.bridge.form_queue(self.rows)

    def test_release_lapped_cars_enabled(self):
        frame = self.bridge.release_lapped_cars(self.rows, enabled=True)
        self.assertEqual(frame.phase, SCPhase.QUEUED)
        self.assertEqual(frame.lapped_car_ids, ("car-15", "car-16", "car-17"))
        self.assertEqual(frame.released_lapped_car_ids, ("car-15", "car-16", "car-17"))
        self.assertFalse(frame.overtaking_allowed)

    def test_release_lapped_cars_disabled(self):
        frame = self.bridge.release_lapped_cars(self.rows, enabled=False)
        self.assertEqual(frame.released_lapped_car_ids, ())

    def test_release_requires_formed_queue(self):
        fresh = SafetyCarV86BridgeV89()
        with self.assertRaises(ValueError):
            fresh.release_lapped_cars(self.rows, enabled=True)

    def test_enabled_must_be_explicit_boolean(self):
        with self.assertRaises(TypeError):
            self.bridge.release_lapped_cars(self.rows, enabled=1)

    def test_full_control_sequence(self):
        released = self.bridge.release_lapped_cars(self.rows, enabled=True)
        self.assertEqual(released.queued_count, 18)
        called = self.bridge.call_in(self.rows)
        self.assertEqual(called.phase, SCPhase.SC_IN_THIS_LAP)
        restarted = self.bridge.restart(self.rows)
        self.assertEqual(restarted.phase, SCPhase.RESTARTED)
        self.assertTrue(restarted.overtaking_allowed)


if __name__ == "__main__":
    unittest.main()
