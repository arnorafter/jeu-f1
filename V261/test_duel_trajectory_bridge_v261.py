import unittest
from types import SimpleNamespace

from V261 import live_race_session_v261 as live
from V377.lateral_motion_v377 import LateralMotionRunV377, LateralMotionSampleV377


class LiveDuelTrajectoryBridgeV261Tests(unittest.TestCase):
    def setUp(self):
        self.session = live._Session("trajectory-test", "Test GP", "Driver 1",
                                     "CAR-01", 5, 1.0, {})
        self.session.status = "running"
        self.session.race_cars = tuple(
            SimpleNamespace(car_id=f"CAR-{i:02d}") for i in range(1, 19)
        )
        with live._SESSIONS_LOCK:
            live._SESSIONS[self.session.session_id] = self.session

    def tearDown(self):
        with live._SESSIONS_LOCK:
            live._SESSIONS.pop(self.session.session_id, None)

    def make_run(self):
        samples = {
            f"CAR-{i:02d}": (
                LateralMotionSampleV377(0.0, 0.0, 180.0, -1.0),
                LateralMotionSampleV377(0.1, 5.0, 181.0, -0.5),
                LateralMotionSampleV377(0.2, 10.1, 182.0, 0.0),
            )
            for i in range(1, 19)
        }
        return LateralMotionRunV377(5000.0, samples)

    def test_publishes_synchronized_pair_to_live_snapshot(self):
        result = live.publish_duel_trajectory_v261(
            self.session.session_id, self.make_run(), "CAR-01", "CAR-02", lap=2
        )
        self.assertTrue(result["accepted"])
        state = live.get_live_race_v261(self.session.session_id)["snapshot"]["duel_trajectory"]
        self.assertEqual(state["sample_count"], 3)
        self.assertEqual(state["samples"][1]["attacker"]["lateral_offset_m"], -0.5)
        self.assertFalse(state["gap_used_as_geometry"])

    def test_rejects_unsynchronized_pair(self):
        run = self.make_run()
        samples = dict(run.samples_by_car)
        samples["CAR-02"] = (
            LateralMotionSampleV377(0.0, 0.0, 180.0, -1.0),
            LateralMotionSampleV377(0.11, 5.0, 181.0, -0.5),
            LateralMotionSampleV377(0.2, 10.1, 182.0, 0.0),
        )
        invalid = LateralMotionRunV377(run.circuit_length_m, samples)
        with self.assertRaisesRegex(ValueError, "synchronized"):
            live.publish_duel_trajectory_v261(
                self.session.session_id, invalid, "CAR-01", "CAR-02", lap=2
            )


if __name__ == "__main__":
    unittest.main()
