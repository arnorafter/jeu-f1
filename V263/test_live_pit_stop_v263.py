import time
import unittest

from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
from V117.fixtures_v117 import synthetic_complete_input
from V258.live_grand_prix_interaction_v258 import RaceInteractionError
from V261.live_race_session_v261 import (
    get_live_race_v261, queue_player_command_v261, start_live_race_v261,
    press_pit_action_v263,
)


class LivePitStopV263Tests(unittest.TestCase):
    def wait_for(self, session_id, predicate, timeout=8):
        deadline = time.time() + timeout
        state = get_live_race_v261(session_id)
        while time.time() < deadline:
            if predicate(state):
                return state
            if state["status"] in ("completed", "error"):
                break
            time.sleep(0.01)
            state = get_live_race_v261(session_id)
        self.fail("Timed out waiting for live pit state: " + repr(state))

    def wait_for_finish(self, session_id, timeout=8):
        deadline = time.time() + timeout
        state = get_live_race_v261(session_id)
        while state["status"] in ("starting", "running") and time.time() < deadline:
            pit = (state["snapshot"].get("pit_interaction") or {})
            if pit.get("waiting_for") == "STOP":
                press_pit_action_v263(session_id, "STOP")
            elif pit.get("waiting_for") == "RELEASE":
                press_pit_action_v263(session_id, "RELEASE")
            time.sleep(0.03)
            state = get_live_race_v261(session_id)
        self.assertEqual(state["status"], "completed", state["error"])
        return state

    def test_stop_and_release_pause_real_player_pit_event(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.2)
        sid = started["session_id"]
        self.wait_for(
            sid,
            lambda s: s["current_lap"] == 2 and s["waiting_for_player"],
        )
        accepted = queue_player_command_v261(sid, {"pit_compound": "Hard"})
        self.assertTrue(accepted["accepted"])
        self.assertEqual(accepted["applies_on_lap"], 2)

        at_box = self.wait_for(
            sid,
            lambda s: (s["snapshot"].get("pit_interaction") or {}).get("waiting_for") == "STOP",
        )
        pit = at_box["snapshot"]["pit_interaction"]
        self.assertEqual(pit["phase"], "STOP_WINDOW_OPEN")
        self.assertEqual(pit["compound_fitted"], "Hard")
        self.assertGreater(pit["pit_lane_loss_s"], 0)
        self.assertGreater(pit["tyre_change_s"], 0)
        self.assertAlmostEqual(
            pit["total_loss_s"], pit["pit_lane_loss_s"] + pit["tyre_change_s"], places=3
        )
        with self.assertRaises(RaceInteractionError):
            press_pit_action_v263(sid, "RELEASE")

        stopped = press_pit_action_v263(sid, "STOP")
        self.assertEqual(stopped["phase"], "STOPPED")
        ready = self.wait_for(
            sid,
            lambda s: (s["snapshot"].get("pit_interaction") or {}).get("waiting_for") == "RELEASE",
        )
        pit = ready["snapshot"]["pit_interaction"]
        self.assertEqual(pit["phase"], "RELEASE_READY")
        self.assertTrue(pit["pitman_release_signalled"])
        self.assertEqual(pit["stop_button_presses"], 1)

        released = press_pit_action_v263(sid, "RELEASE")
        self.assertEqual(released["phase"], "RELEASED")
        self.assertEqual(released["release_button_presses"], 1)

        final = self.wait_for_finish(sid)
        self.assertEqual(len(final["final_classification"]), 18)
        self.assertFalse(final["snapshot"]["future_information_used"])

    def test_stop_is_rejected_before_box_marker(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.2)
        sid = started["session_id"]
        self.wait_for(sid, lambda s: s["status"] == "running" and s["waiting_for_player"])
        with self.assertRaises(RaceInteractionError):
            press_pit_action_v263(sid, "STOP")
        # Let the session finish so this test never leaks a running worker.
        deadline = time.time() + 8
        state = get_live_race_v261(sid)
        while state["status"] in ("starting", "running") and time.time() < deadline:
            pit = (state["snapshot"].get("pit_interaction") or {})
            if pit.get("waiting_for") == "STOP":
                press_pit_action_v263(sid, "STOP")
            elif pit.get("waiting_for") == "RELEASE":
                press_pit_action_v263(sid, "RELEASE")
            time.sleep(0.03)
            state = get_live_race_v261(sid)
        self.assertEqual(state["status"], "completed", state["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
