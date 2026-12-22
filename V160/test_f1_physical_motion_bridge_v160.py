import unittest
from V160.f1_physical_motion_bridge_v160 import (
    PhysicalMotionBridgeV160, SynchronizedMotionFrameV160,
    VehicleMotionStateV160, to_v92_samples_v160,
)

IDS = tuple(f"CAR-{i:02d}" for i in range(18))

def frame(t, speeds=None):
    speeds = speeds or {car: 180.0 for car in IDS}
    return SynchronizedMotionFrameV160(t, {
        car: VehicleMotionStateV160(speeds[car], 70.0, 0.0, 0.5) for car in IDS
    })

class PhysicalMotionBridgeTests(unittest.TestCase):
    def test_integrates_speed_into_per_car_progress_and_v92_samples(self):
        bridge = PhysicalMotionBridgeV160(IDS, 1000.0)
        bridge.push(frame(0.0))
        snapshot = bridge.push(frame(0.5))
        self.assertEqual(len(snapshot), 18)
        self.assertAlmostEqual(snapshot[0].distance_m, 25.0, places=5)
        result = bridge.finish()
        samples = to_v92_samples_v160(result)
        self.assertEqual(len(samples), 36)
        self.assertEqual(result.provenance, "SIMULATION_GENERATED")

    def test_each_car_gets_its_own_distance_and_lap_counter(self):
        bridge = PhysicalMotionBridgeV160(IDS, 100.0, {**{car: 0.0 for car in IDS}, IDS[0]: 37.5})
        bridge.push(frame(0.0))
        speeds = {car: 360.0 for car in IDS}
        speeds[IDS[0]] = 720.0
        bridge.push(frame(0.5, speeds))
        samples = bridge.finish().samples
        first_tick = samples[:18]
        second_tick = samples[18:]
        self.assertEqual(first_tick[0].lap, 1)
        self.assertAlmostEqual(first_tick[0].distance_m, 37.5)
        self.assertEqual(second_tick[0].lap, 2)
        self.assertEqual(second_tick[0].distance_m, 0.0)
        self.assertEqual(second_tick[1].lap, 1)
        self.assertAlmostEqual(second_tick[1].distance_m, 37.5)

    def test_rejects_unsynchronized_or_incomplete_grid(self):
        bridge = PhysicalMotionBridgeV160(IDS, 1000.0)
        with self.assertRaisesRegex(ValueError, "exactly the 18"):
            bridge.push(SynchronizedMotionFrameV160(0.0, {}))

    def test_rejects_non_monotonic_time_and_large_sampling_gap(self):
        bridge = PhysicalMotionBridgeV160(IDS, 1000.0)
        bridge.push(frame(1.0))
        with self.assertRaisesRegex(ValueError, "increase strictly"):
            bridge.push(frame(1.0))
        bridge = PhysicalMotionBridgeV160(IDS, 1000.0)
        bridge.push(frame(0.0))
        with self.assertRaisesRegex(ValueError, "exceeds 0.75"):
            bridge.push(frame(0.8))

    def test_accepts_zero_speed_and_blended_throttle_brake(self):
        bridge = PhysicalMotionBridgeV160(IDS, 1000.0)
        vehicles = dict(frame(0.0).vehicles)
        vehicles[IDS[0]] = VehicleMotionStateV160(0.0, 5.0, 10.0, 0.0)
        snapshot = bridge.push(SynchronizedMotionFrameV160(0.0, vehicles))
        self.assertEqual(snapshot[0].speed_kmh, 0.0)

    def test_rejects_invalid_controls(self):
        bridge = PhysicalMotionBridgeV160(IDS, 1000.0)
        bad = dict(frame(0.0).vehicles)
        bad[IDS[0]] = VehicleMotionStateV160(100.0, 101.0, 0.0, 0.0)
        with self.assertRaisesRegex(ValueError, "percentages"):
            bridge.push(SynchronizedMotionFrameV160(0.0, bad))

    def test_does_not_infer_progress_from_lap_time(self):
        bridge = PhysicalMotionBridgeV160(IDS, 1000.0)
        bridge.push(frame(0.0))
        bridge.push(frame(0.5))
        self.assertAlmostEqual(bridge.finish().samples[18].distance_m, 25.0)

if __name__ == "__main__":
    unittest.main(verbosity=2)
