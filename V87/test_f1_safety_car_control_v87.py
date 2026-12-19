import unittest
from f1_safety_car_control_v87 import SCCar, SCPhase, SafetyCarControllerV87


def field():
    return [
        SCCar("A", 10, 900.0),
        SCCar("B", 10, 902.0),
        SCCar("C", 9, 890.0),
        SCCar("D", 8, 880.0),
        SCCar("E", 10, 903.0, retired=True),
    ]


class SafetyCarV87Tests(unittest.TestCase):
    def test_deploy_and_queue_order_are_deterministic(self):
        sc = SafetyCarControllerV87()
        deployed = sc.deploy(field())
        self.assertEqual(deployed.phase, SCPhase.DEPLOYED)
        self.assertFalse(deployed.overtaking_allowed)
        queued = sc.form_queue(field())
        self.assertEqual(queued.phase, SCPhase.QUEUED)
        self.assertEqual(queued.ordered_car_ids, ("A", "B", "C", "D"))
        self.assertEqual(queued.queued_count, 4)

    def test_lapped_cars_are_not_released_without_explicit_race_control(self):
        sc = SafetyCarControllerV87()
        sc.deploy(field()); sc.form_queue(field())
        held = sc.release_lapped_cars(field(), enabled=False)
        self.assertEqual(held.released_lapped_car_ids, ())
        released = sc.release_lapped_cars(field(), enabled=True)
        self.assertEqual(released.released_lapped_car_ids, ("C", "D"))

    def test_restart_requires_call_in_and_restores_overtaking(self):
        sc = SafetyCarControllerV87()
        sc.deploy(field()); sc.form_queue(field())
        with self.assertRaisesRegex(ValueError, "called in"):
            sc.restart(field())
        called = sc.call_in(field())
        self.assertEqual(called.phase, SCPhase.SC_IN_THIS_LAP)
        self.assertFalse(called.overtaking_allowed)
        green = sc.restart(field())
        self.assertEqual(green.phase, SCPhase.RESTARTED)
        self.assertTrue(green.overtaking_allowed)

    def test_retired_cars_are_excluded_and_duplicate_ids_rejected(self):
        sc = SafetyCarControllerV87()
        frame = sc.deploy(field())
        self.assertEqual(frame.total_active, 4)
        with self.assertRaisesRegex(ValueError, "unique"):
            sc.form_queue([SCCar("A", 1, 1), SCCar("A", 1, 2)])

    def test_invalid_transition_is_rejected(self):
        sc = SafetyCarControllerV87()
        with self.assertRaisesRegex(ValueError, "already active"):
            sc.deploy(field()); sc.deploy(field())


if __name__ == "__main__":
    unittest.main(verbosity=2)
