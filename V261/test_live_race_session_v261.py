import time
import unittest

from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
from V117.fixtures_v117 import synthetic_complete_input
from V261 import live_race_session_v261 as live_session
from V261.live_race_session_v261 import (
    ask_race_engineer_v261, get_live_race_v261,
    queue_player_command_v261, start_live_race_v261,
)


class LiveGrandPrixSessionV261Tests(unittest.TestCase):
    def complete_payload(self):
        payload = synthetic_complete_input()
        profiles = load_driver_profiles_v116()
        payload["selected_setups_by_driver"] = {
            profile.driver: {
                "front_wing": 50, "rear_wing": 50, "ride_height": 50,
                "engine_race_mode": 50, "engine_qualifying_mode": 50,
                "suspension": 50, "brake_balance": 50, "differential": 50,
            }
            for profile in profiles
        }
        return payload

    def wait_for_finish(self, session_id):
        deadline = time.time() + 8
        state = get_live_race_v261(session_id)
        while state["status"] in ("starting", "running") and time.time() < deadline:
            time.sleep(0.03)
            state = get_live_race_v261(session_id)
        self.assertEqual(state["status"], "completed", state["error"])
        return state

    def test_runs_real_18_car_race_and_applies_player_commands(self):
        payload = self.complete_payload()
        driver = load_driver_profiles_v116()[0].driver
        started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.15)
        sid = started["session_id"]
        accepted = queue_player_command_v261(
            sid, {"engine_mode": "Performance", "pit_compound": "Hard"}
        )
        self.assertTrue(accepted["accepted"])
        self.assertEqual(accepted["applies_on_lap"], 1)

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

    def test_live_physics_snapshot_uses_latest_completed_lap(self):
        payload = self.complete_payload()
        driver = load_driver_profiles_v116()[0].driver
        started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.4)
        sid = started["session_id"]

        deadline = time.time() + 6
        state = get_live_race_v261(sid)
        while (state["current_lap"] < 3 or not state["waiting_for_player"]) and time.time() < deadline:
            time.sleep(0.02)
            state = get_live_race_v261(sid)

        try:
            self.assertGreaterEqual(state["current_lap"], 3)
            snapshot = state["snapshot"]
            physics = snapshot["player_physics"]
            self.assertEqual(physics["lap"], state["current_lap"] - 1)
            self.assertTrue(physics["safety_car"])
            # The classification intentionally publishes fuel rounded to 0.01 kg;
            # the physical ledger retains its higher-precision value.
            self.assertAlmostEqual(
                physics["fuel_after_kg"], snapshot["player"]["fuel_remaining_kg"], places=2
            )
        finally:
            # Always release the single-GP server slot, even if an assertion fails.
            self.wait_for_finish(sid)

    def test_continue_is_only_accepted_during_a_live_player_decision_window(self):
        payload = self.complete_payload()
        driver = load_driver_profiles_v116()[0].driver
        started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=1.5)
        sid = started["session_id"]

        try:
            deadline = time.time() + 5
            state = get_live_race_v261(sid)
            while not state["waiting_for_player"] and time.time() < deadline:
                time.sleep(0.01)
                state = get_live_race_v261(sid)
            self.assertTrue(state["waiting_for_player"])

            session = live_session._SESSIONS[sid]
            with session.lock:
                current_lap = session.current_lap
                session.waiting = False
            with self.assertRaisesRegex(ValueError, "decision window"):
                queue_player_command_v261(sid, {"continue": True})
            with self.assertRaisesRegex(ValueError, "explicitly true"):
                queue_player_command_v261(sid, {"continue": False})
            with session.lock:
                session.waiting = True

            accepted = queue_player_command_v261(sid, {"continue": True})
            self.assertTrue(accepted["accepted"])
            self.assertEqual(accepted["applies_on_lap"], current_lap)

            deadline = time.time() + 1
            state = get_live_race_v261(sid)
            while state["current_lap"] <= current_lap and state["status"] == "running" and time.time() < deadline:
                time.sleep(0.01)
                state = get_live_race_v261(sid)
            self.assertGreater(state["current_lap"], current_lap)
        finally:
            self.wait_for_finish(sid)

    def test_engineer_answers_only_from_completed_lap_observations(self):
        payload = self.complete_payload()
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

    def test_live_gp_binds_explicit_eight_parameter_setups_through_v253(self):
        from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
        payload = synthetic_complete_input()
        profiles = load_driver_profiles_v116()
        setups = {
            profile.driver: {
                "front_wing": 50, "rear_wing": 50, "ride_height": 50,
                "engine_race_mode": 50, "engine_qualifying_mode": 50,
                "suspension": 50, "brake_balance": 50, "differential": 50,
            }
            for profile in profiles
        }
        plan = live_session._build_gp_plan_v261(
            {**payload, "selected_setups_by_driver": setups}, "Abu Dhabi"
        )
        self.assertTrue(plan.config.require_setup_penalty)
        self.assertEqual(len(plan.cars), 18)
        self.assertTrue(all(car.setup_penalty_seconds_per_lap >= 0 for car in plan.cars))

    def test_live_gp_enforces_frozen_two_slick_compound_rule(self):
        payload = self.complete_payload()
        payload["drivers"] = [
            {**driver, "starting_compound": "Medium"}
            for driver in payload["drivers"]
        ]
        payload["rounds"] = [
            {**round_data, "pit_plans": []}
            for round_data in payload["rounds"]
        ]
        with self.assertRaisesRegex(ValueError, "at least two slick compounds"):
            live_session._build_gp_plan_v261(payload, "Abu Dhabi")
            from V94.f1_tyre_strategy_v94 import validate_dry_strategy_v94
            plan = live_session._build_gp_plan_v261(payload, "Abu Dhabi")
            validate_dry_strategy_v94(plan.cars, plan.config)

    def test_live_gp_rejects_incomplete_explicit_setup_map(self):
        payload = synthetic_complete_input()
        with self.assertRaisesRegex(ValueError, "every driver"):
            live_session._build_gp_plan_v261(
                {**self.complete_payload(), "selected_setups_by_driver": {}}, "Abu Dhabi"
            )

    def test_rejects_unknown_session_and_invalid_command(self):
        with self.assertRaises(KeyError):
            get_live_race_v261("missing")
        payload = self.complete_payload()
        driver = load_driver_profiles_v116()[0].driver
        sid = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.15)["session_id"]
        with self.assertRaises(ValueError):
            queue_player_command_v261(sid, {"engine_mode": "CHEAT"})
        self.wait_for_finish(sid)


if __name__ == "__main__":
    unittest.main(verbosity=2)
