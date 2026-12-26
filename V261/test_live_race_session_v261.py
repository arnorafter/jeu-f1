import time
import unittest

from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
from V117.fixtures_v117 import synthetic_complete_input
from V261.live_race_session_v261 import (
    ask_race_engineer_v261, get_live_race_v261,
    queue_player_command_v261, start_live_race_v261,
)


class LiveGrandPrixSessionV261Tests(unittest.TestCase):
    def wait_for_finish(self, session_id):
        deadline = time.time() + 8
        state = get_live_race_v261(session_id)
        while state["status"] in ("starting", "running") and time.time() < deadline:
            time.sleep(0.03)
            state = get_live_race_v261(session_id)
        self.assertEqual(state["status"], "completed", state["error"])
        return state

    def test_runs_real_18_car_race_and_applies_player_commands(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.2)
        sid = started["session_id"]

        deadline = time.time() + 5
        state = get_live_race_v261(sid)
        while not (
            state["current_lap"] == 2 and state["waiting_for_player"]
        ) and state["status"] in ("starting", "running") and time.time() < deadline:
            time.sleep(0.01)
            state = get_live_race_v261(sid)
        self.assertEqual(state["current_lap"], 2, state["error"])
        accepted = queue_player_command_v261(
            sid, {"engine_mode": "Performance", "pit_compound": "Hard"}
        )
        self.assertTrue(accepted["accepted"])
        self.assertEqual(accepted["applies_on_lap"], 2)

        deadline = time.time() + 8
        state = get_live_race_v261(sid)
        while state["status"] in ("starting", "running") and time.time() < deadline:
            time.sleep(0.03)
            state = get_live_race_v261(sid)
        self.assertEqual(state["status"], "completed", state["error"])
        self.assertEqual(len(state["final_classification"]), 18)
        self.assertEqual(state["snapshot"]["lap"], state["race_laps"])
        self.assertFalse(state["snapshot"]["future_information_used"])
        self.assertFalse(state["snapshot"]["hidden_optima_accessed"])
        pit_stops = state["snapshot"]["engineer_state"]["stint_history"]
        self.assertEqual(len(pit_stops), 1)
        pit_stop = pit_stops[0]
        self.assertEqual(pit_stop["lap"], 2)
        self.assertEqual(pit_stop["compound_fitted"], "Hard")
        self.assertEqual(pit_stop["pit_lane_loss_s"], 18.0)
        self.assertGreater(pit_stop["tyre_change_s"], 0)
        self.assertAlmostEqual(
            pit_stop["total_loss_s"],
            pit_stop["pit_lane_loss_s"] + pit_stop["tyre_change_s"],
            places=3,
        )

    def test_engineer_answers_only_from_completed_lap_observations(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.15)
        sid = started["session_id"]
        deadline = time.time() + 5
        answer = ask_race_engineer_v261(sid, "TYRES")
        while not answer.get("available") and time.time() < deadline:
            time.sleep(0.03)
            answer = ask_race_engineer_v261(sid, "TYRES")
        self.assertTrue(answer["available"])
        self.assertIn("tyre_states", answer["facts"])
        self.assertFalse(answer["forecast_invented"])
        self.assertFalse(answer["hidden_optima_accessed"])
        self.wait_for_finish(sid)

    def test_rejects_unknown_session_and_invalid_command(self):
        with self.assertRaises(KeyError):
            get_live_race_v261("missing")
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        sid = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.15)["session_id"]
        with self.assertRaises(ValueError):
            queue_player_command_v261(sid, {"engine_mode": "CHEAT"})
        self.wait_for_finish(sid)


if __name__ == "__main__":
    unittest.main(verbosity=2)
