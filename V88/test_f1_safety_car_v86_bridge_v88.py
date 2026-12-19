import unittest
from dataclasses import dataclass
from f1_safety_car_v86_bridge_v88 import cars_from_v86_snapshot, SafetyCarV86BridgeV88
from f1_safety_car_control_v87 import SCPhase

@dataclass
class Standing:
    lap: int
    car_id: str
    elapsed_s: float

def snapshot(lap=12):
    return [Standing(lap, "CAR-02", 1082.0), Standing(lap, "CAR-01", 1080.0),
            Standing(lap, "CAR-03", 1085.0)]

class V86V87BridgeTests(unittest.TestCase):
    def test_snapshot_is_converted_and_sorted_by_race_time(self):
        cars = cars_from_v86_snapshot(snapshot())
        ordered = sorted(cars, key=lambda x: (-x.completed_laps, x.elapsed_s, x.car_id))
        self.assertEqual([c.car_id for c in ordered], ["CAR-01", "CAR-02", "CAR-03"])
    def test_full_control_lifecycle_uses_same_snapshot_contract(self):
        bridge = SafetyCarV86BridgeV88(); rows = snapshot()
        self.assertEqual(bridge.deploy(rows).phase, SCPhase.DEPLOYED)
        self.assertEqual(bridge.form_queue(rows).ordered_car_ids, ("CAR-01", "CAR-02", "CAR-03"))
        self.assertEqual(bridge.call_in(rows).phase, SCPhase.SC_IN_THIS_LAP)
        restarted = bridge.restart(rows)
        self.assertEqual(restarted.phase, SCPhase.RESTARTED)
        self.assertTrue(restarted.overtaking_allowed)
    def test_mixed_lap_snapshots_are_rejected(self):
        rows = snapshot(); rows[-1].lap = 11
        with self.assertRaisesRegex(ValueError, "exactly one lap"): cars_from_v86_snapshot(rows)
    def test_duplicate_ids_are_rejected_before_controller(self):
        rows = snapshot(); rows[-1].car_id = "CAR-01"
        with self.assertRaisesRegex(ValueError, "duplicate"): cars_from_v86_snapshot(rows)
    def test_empty_and_invalid_time_snapshots_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "empty"): cars_from_v86_snapshot([])
        rows = snapshot(); rows[0].elapsed_s = -1
        with self.assertRaisesRegex(ValueError, "Invalid"): cars_from_v86_snapshot(rows)

if __name__ == "__main__":
    unittest.main(verbosity=2)
