import sys
import types
import unittest
from types import SimpleNamespace

# The bridge tests exercise V261 -> V161 -> V377 only. Keep the unrelated
# historical V101 race-engine dependency out of this focused import path.
_engine = types.ModuleType("f1_event_driven_race_engine_v101")
_engine.ENGINE_MODES = ("Economy", "Normal", "Performance")
_engine.SLICK_COMPOUNDS = ("Soft", "Medium", "Hard")
sys.modules.setdefault("f1_event_driven_race_engine_v101", _engine)

# V315 imports the package-qualified V101 name for its config base class.
_v101_package = sys.modules.setdefault("V101", types.ModuleType("V101"))
_v101_package.__path__ = []
_v101_package_engine = types.ModuleType("V101.f1_event_driven_race_engine_v101")
_v101_package_engine.RaceConfigV91 = type("RaceConfigV91", (), {})
sys.modules.setdefault("V101.f1_event_driven_race_engine_v101", _v101_package_engine)

# Weather setup is outside the motion bridge's test boundary.
_weather = types.ModuleType("V298.live_race_weather_v298")
_weather.observe_live_weather_v298 = lambda *args, **kwargs: {}
_weather.prepare_live_weather_v298 = lambda *args, **kwargs: {}
sys.modules.setdefault("V298.live_race_weather_v298", _weather)

_rain = types.ModuleType("V315.live_rain_config_v315")
_rain.prepare_live_rain_config_v315 = lambda *args, **kwargs: (None, {})
sys.modules.setdefault("V315.live_rain_config_v315", _rain)

_incident_engine = types.ModuleType("V373.incident_enabled_race_engine_v373")
_incident_engine.simulate_incident_enabled_race_v373 = lambda *args, **kwargs: None
sys.modules.setdefault("V373.incident_enabled_race_engine_v373", _incident_engine)

from V261 import live_race_session_v261 as live
from V161.f1_time_step_motion_engine_v161 import (
    MotionFrameV161, MotionRunV161, MotionStateV161,
)
from V377.lateral_motion_v377 import (
    LateralMotionRunV377, LateralMotionSampleV377, LateralTargetV377,
)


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


    def test_runs_explicit_v161_to_v377_to_v261_bridge(self):
        car_ids = tuple(f"CAR-{i:02d}" for i in range(1, 19))
        frames = []
        for tick, distance in ((0.0, 100.0), (0.1, 105.0), (0.2, 110.0)):
            vehicles = {
                car_id: MotionStateV161(
                    car_id, distance + index * 0.2, 180.0,
                    80.0, 0.0, 0.0
                )
                for index, car_id in enumerate(car_ids)
            }
            frames.append(MotionFrameV161(tick, vehicles))
        motion = MotionRunV161(tuple(frames), 5000.0, 0.1)
        targets = {
            car_id: (
                LateralTargetV377(0.0, -1.0),
                LateralTargetV377(0.2, 0.0),
            )
            for car_id in car_ids
        }
        limits = {car_id: 5.0 for car_id in car_ids}
        result = live.publish_motion_run_duel_v261(
            self.session.session_id, motion, targets, limits,
            "CAR-01", "CAR-02", lap=2
        )
        self.assertTrue(result["accepted"])
        state = live.get_live_race_v261(self.session.session_id)["snapshot"]["duel_trajectory"]
        self.assertEqual(state["source"], "V377_LATERAL_MOTION_RUN")
        self.assertEqual(state["sample_count"], 3)
        self.assertEqual(state["attacker_id"], "CAR-01")
        self.assertEqual(state["defender_id"], "CAR-02")


    def test_live_provider_adapter_invokes_source_and_publishes_duel(self):
        car_ids = tuple(f"CAR-{i:02d}" for i in range(1, 19))
        frames = []
        for tick, distance in ((0.0, 100.0), (0.1, 105.0), (0.2, 110.0)):
            vehicles = {
                car_id: MotionStateV161(
                    car_id, distance + index * 0.2, 180.0, 80.0, 0.0, 0.0
                )
                for index, car_id in enumerate(car_ids)
            }
            frames.append(MotionFrameV161(tick, vehicles))
        motion = MotionRunV161(tuple(frames), 5000.0, 0.1)
        targets = {
            car_id: (LateralTargetV377(0.0, -1.0), LateralTargetV377(0.2, 0.0))
            for car_id in car_ids
        }
        limits = {car_id: 5.0 for car_id in car_ids}
        calls = []

        def provider(session_id, gp, lap, standings, ledger, pits, race_cars):
            calls.append((session_id, gp, lap, len(race_cars)))
            return {
                "motion_run": motion,
                "targets_by_car": targets,
                "max_lateral_speed_mps_by_car": limits,
                "attacker_id": "CAR-01",
                "defender_id": "CAR-02",
            }

        self.session.duel_motion_source_status = {
            "configured": True, "active": False, "source": "TEST", "last_error": None
        }
        result = live._publish_provider_duel_motion_v261(
            self.session, provider, 2, (), (), (), self.session.race_cars
        )
        self.assertTrue(result["accepted"])
        self.assertEqual(calls, [("trajectory-test", "Test GP", 2, 18)])
        self.assertTrue(self.session.snapshot["duel_motion_source"]["active"])
        self.assertEqual(self.session.snapshot["duel_trajectory"]["attacker_id"], "CAR-01")

    def test_live_provider_adapter_records_missing_motion_without_fabrication(self):
        self.session.duel_motion_source_status = {
            "configured": True, "active": False, "source": "TEST", "last_error": None
        }
        result = live._publish_provider_duel_motion_v261(
            self.session, lambda *args: None, 2, (), (), (), self.session.race_cars
        )
        self.assertIsNone(result)
        self.assertFalse(self.session.snapshot["duel_motion_source"]["active"])
        self.assertIsNone(self.session.snapshot["duel_motion_source"]["last_error"])

    def test_live_provider_adapter_rejects_a_sample_from_another_lap(self):
        self.session.duel_motion_source_status = {
            "configured": True, "active": False, "source": "TEST", "last_error": None
        }
        provider_result = {
            "motion_run": None,
            "targets_by_car": {},
            "max_lateral_speed_mps_by_car": {},
            "attacker_id": "CAR-01",
            "defender_id": "CAR-02",
            "lap": 1,
        }
        with self.assertRaisesRegex(ValueError, "matching the current live lap"):
            live._publish_provider_duel_motion_v261(
                self.session, lambda *args: provider_result,
                2, (), (), (), self.session.race_cars
            )
        self.assertFalse(self.session.snapshot.get("duel_trajectory"))
        self.assertFalse(self.session.duel_motion_source_status["active"])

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
