import time
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
from V311.pilot_circuit_chrono_matrix_v311 import build_pilot_circuit_matrix_v311
from V316.pilot_circuit_affinity_v316 import BARÈME, load_affinity_matrix_v316
from V120.f1_car_potential_generator_v120 import calculate_team_gp_car_potential_v120
from V132.f1_detailed_portion_chrono_v132 import calculate_detailed_circuit_base_chrono_v132
from V92.f1_vehicle_potential_v92 import prepare_grid_v92
from V117.fixtures_v117 import synthetic_complete_input
from V261 import live_race_session_v261 as live_session
from V261.live_race_session_v261 import (
    ask_race_engineer_v261, get_live_race_v261,
    queue_player_command_v261, start_live_race_v261,
)


class LiveGrandPrixSessionV261Tests(unittest.TestCase):
    def setUp(self):
        # Each test owns an isolated in-memory session registry. A timed-out
        # worker from an earlier test must never block the next test's GP.
        with live_session._SESSIONS_LOCK:
            live_session._SESSIONS.clear()
            live_session._ACTIVE_SESSION = None

    def test_live_race_screen_exposes_driver_and_circuit_time_impact(self):
        screen = (live_session.__file__.replace("live_race_session_v261.py", "race.html"))
        from pathlib import Path
        html = Path(screen).read_text(encoding="utf-8")
        for marker in ("driverChronoDelta", "driverAffinityGain", "driverNetDelta",
                       "impact.chrono_delta_s_per_lap", "impact.affinity_gain_s_per_lap"):
            self.assertIn(marker, html)


    def test_v460_slow_reaction_has_no_time_penalty(self):
        session = SimpleNamespace(
            session_id="slow-reaction", lock=live_session.RLock(),
            race_control_banner=None, snapshot={},
            restart_start_event=live_session.Event(),
            restart_start_clicked_at=None,
            restart_start_lights_out_at=None,
            restart_start_phase=None,
        )
        waits = [False, False, False, False, False, True]
        def wait(timeout=None):
            result = waits.pop(0)
            if result:
                session.restart_start_clicked_at = session.restart_start_lights_out_at + 0.8
                session.restart_start_event.set()
            return result
        with patch.object(session.restart_start_event, "wait", side_effect=wait), \
             patch.object(live_session, "sleep"), \
             patch.object(live_session, "build_start_signal_v210",
                          return_value=SimpleNamespace(
                              blue_prestart_duration_s=0.0,
                              lights_out_delay_after_fifth_red_s=1.0)), \
             patch.object(live_session, "monotonic", return_value=10.0):
            delay = live_session._run_manual_restart_start_v261(session, 58)
        self.assertEqual(delay, 0.0)
        self.assertEqual(session.race_control_banner["phase"], "completed")
        self.assertEqual(session.race_control_banner["remaining_laps"], 3)
        self.assertIn("Aucune pénalité de temps", session.race_control_banner["message"])

    def test_v460_early_button_press_gets_only_approved_five_second_penalty(self):
        session = SimpleNamespace(
            session_id="false-start", lock=live_session.RLock(),
            race_control_banner=None, snapshot={},
            restart_start_event=live_session.Event(),
            restart_start_clicked_at=None,
            restart_start_lights_out_at=None,
            restart_start_phase=None,
        )
        def wait(timeout=None):
            session.restart_start_event.set()
            return True
        with patch.object(session.restart_start_event, "wait", side_effect=wait), \
             patch.object(live_session, "sleep"), \
             patch.object(live_session, "build_start_signal_v210",
                          return_value=SimpleNamespace(
                              blue_prestart_duration_s=0.0,
                              lights_out_delay_after_fifth_red_s=1.0)):
            delay = live_session._run_manual_restart_start_v261(session, 58)
        self.assertEqual(delay, live_session.FALSE_START_PENALTY_S)
        self.assertIn("FAUX DÉPART", session.race_control_banner["title"])
        self.assertIn("5 secondes", session.race_control_banner["message"])

    def test_v460_red_flag_restart_waits_30_seconds_before_v210_start_sequence(self):
        session = SimpleNamespace(
            session_id="countdown-30-seconds", lock=live_session.RLock(),
            race_control_banner=None, snapshot={},
            restart_start_event=live_session.Event(),
            restart_start_clicked_at=None,
            restart_start_lights_out_at=None,
            restart_start_phase=None,
        )
        sleep_calls = []
        wait_calls = []
        def wait(timeout=None):
            wait_calls.append(timeout)
            if len(wait_calls) == 6:
                session.restart_start_clicked_at = session.restart_start_lights_out_at + 0.1
                session.restart_start_event.set()
                return True
            return False

        signal = SimpleNamespace(
            blue_prestart_duration_s=5.0,
            lights_out_delay_after_fifth_red_s=2.0,
        )
        with patch.object(session.restart_start_event, "wait", side_effect=wait), \
             patch.object(live_session, "sleep", side_effect=sleep_calls.append), \
             patch.object(live_session, "build_start_signal_v210", return_value=signal), \
             patch.object(live_session, "monotonic", return_value=10.0):
            delay = live_session._run_manual_restart_start_v261(session, 59)

        self.assertEqual(sleep_calls, [live_session.RESTART_RED_FLAG_COUNTDOWN_SECONDS, 5.0])
        self.assertEqual(live_session.RESTART_RED_FLAG_COUNTDOWN_SECONDS, 30)
        self.assertEqual(wait_calls, [1.0, 1.0, 1.0, 1.0, 2.0, None])
        self.assertEqual(delay, 0.0)
        self.assertEqual(session.race_control_banner["phase"], "completed")
        self.assertIn("La course reprend pour trois tours",
                      session.race_control_banner["message"])

    def test_v459_manual_restart_command_only_during_start_lights(self):
        session = SimpleNamespace(
            session_id="restart-test", status="running",
            lock=live_session.RLock(), current_lap=59, race_laps=63,
            waiting=False, commands={}, wake=live_session.Event(),
            restart_start_phase="countdown",
            restart_start_event=live_session.Event(),
        )
        with patch.object(live_session, "_SESSIONS", {"restart-test": session}):
            with self.assertRaisesRegex(ValueError, "only available during the start lights"):
                queue_player_command_v261("restart-test", {"restart_start": True})
            session.restart_start_phase = "lights_out"
            accepted = queue_player_command_v261("restart-test", {"restart_start": True})
            self.assertTrue(accepted["restart_start_requested"])
            self.assertTrue(session.restart_start_event.is_set())
            with self.assertRaisesRegex(ValueError, "already been pressed"):
                queue_player_command_v261("restart-test", {"restart_start": True})

    def test_v459_restart_ui_exposes_manual_start_control(self):
        from pathlib import Path
        html_path = Path(live_session.__file__).with_name("race.html")
        html = html_path.read_text(encoding="utf-8")
        for marker in ('id="restartStartPanel"', 'id="restartStartCountdown"',
                       'id="restartStartLights"', 'id="restartStartButton"',
                       'command({restart_start:true})'):
            self.assertIn(marker, html)

    def test_v455_race_control_banners_and_fixed_three_lap_restart(self):
        session = SimpleNamespace(
            lock=live_session.RLock(),
            race_laps=60,
            player_car_id="player-car",
            race_control_banner=None,
        )
        config = SimpleNamespace(race_laps=60, safety_car_laps=(57, 58, 60))
        event_source = live_session._build_race_control_source_v261(session, config)

        normal = event_source(57, ())
        self.assertTrue(normal.active)
        self.assertEqual(normal.restart_laps, 0)
        self.assertEqual(session.race_control_banner["kind"], "safety_car")

        red_flag = event_source(58, ())
        self.assertTrue(red_flag.active)
        self.assertEqual(red_flag.restart_laps, 3)
        self.assertEqual(session.race_laps, 61)
        self.assertEqual(session.race_control_banner["kind"], "red_flag")
        self.assertEqual(session.race_control_banner["title"], "DRAPEAU ROUGE")

        def complete_manual_restart(test_session, lap):
            test_session.race_control_banner = {
                "kind": "restart", "title": "REPRISE — 3 TOURS",
                "message": "Départ arrêté validé. La course reprend.",
                "phase": "completed", "lap": lap, "remaining_laps": 3,
            }
            return 0.0

        with patch.object(
            live_session, "_run_manual_restart_start_v261",
            side_effect=complete_manual_restart,
        ):
            first_restart = event_source(59, ())
        self.assertFalse(first_restart.active)
        self.assertEqual(first_restart.start_delay_s, 0.0)
        self.assertEqual(session.race_control_banner["kind"], "restart")
        self.assertEqual(session.race_control_banner["remaining_laps"], 3)

        second_restart = event_source(60, ())
        self.assertFalse(second_restart.active)
        self.assertEqual(session.race_control_banner["remaining_laps"], 2)
        self.assertIn("Nouvelle demande de Safety Car ignorée",
                      session.race_control_banner["message"])

        third_restart = event_source(61, ())
        self.assertFalse(third_restart.active)
        self.assertEqual(session.race_control_banner["remaining_laps"], 1)

    def test_v481_lap_60_red_flag_extends_race_to_exactly_63_laps(self):
        session = SimpleNamespace(
            lock=live_session.RLock(),
            race_laps=60,
            player_car_id="player-car",
            race_control_banner=None,
        )
        config = SimpleNamespace(race_laps=60, safety_car_laps=(12, 60))
        event_source = live_session._build_race_control_source_v261(session, config)

        earlier_safety_car = event_source(12, ())
        self.assertTrue(earlier_safety_car.active)
        self.assertEqual(earlier_safety_car.restart_laps, 0)

        red_flag = event_source(60, ())
        self.assertTrue(red_flag.active)
        self.assertEqual(red_flag.restart_laps, 3)
        self.assertEqual(session.race_laps, 63)
        self.assertEqual(session.race_control_banner["kind"], "red_flag")

        def complete_manual_restart(test_session, lap):
            test_session.race_control_banner = {
                "kind": "restart", "title": "REPRISE — 3 TOURS",
                "message": "Départ arrêté validé. La course reprend.",
                "phase": "completed", "lap": lap, "remaining_laps": 3,
            }
            return 0.0

        with patch.object(live_session, "_run_manual_restart_start_v261",
                          side_effect=complete_manual_restart):
            first = event_source(61, ())
        self.assertFalse(first.active)
        self.assertEqual(session.race_control_banner["remaining_laps"], 3)

        second = event_source(62, ())
        self.assertFalse(second.active)
        self.assertEqual(session.race_control_banner["remaining_laps"], 2)

        third = event_source(63, ())
        self.assertFalse(third.active)
        self.assertEqual(session.race_control_banner["remaining_laps"], 1)
        self.assertEqual(session.race_laps, 63)

    def test_manual_restart_start_uses_five_lights_and_v210_reaction_rule(self):
        from threading import Thread

        def run_case(session_id, click_phase):
            session = SimpleNamespace(
                session_id=session_id,
                lock=live_session.RLock(), race_laps=60,
                race_control_banner=None, snapshot={},
                restart_start_event=live_session.Event(),
                restart_start_phase=None, restart_start_clicked_at=None,
                restart_start_lights_out_at=None,
                player_car_id="player-car", status="running",
                waiting=False, current_lap=59, commands={},
            )
            live_session._SESSIONS[session_id] = session
            event_source = live_session._build_race_control_source_v261(
                session, SimpleNamespace(race_laps=60, safety_car_laps=(58,))
            )
            event_source(58, ())
            result = []
            signal = SimpleNamespace(
                blue_prestart_duration_s=0.0,
                lights_out_delay_after_fifth_red_s=0.01,
            )
            with patch.object(live_session, "RESTART_RED_FLAG_COUNTDOWN_SECONDS", 0), \
                 patch.object(live_session, "build_start_signal_v210", return_value=signal), \
                 patch.object(live_session, "monotonic", return_value=10.0):
                worker = Thread(target=lambda: result.append(event_source(59, ())))
                worker.start()
                deadline = time.time() + 7
                target = "lights_out" if click_phase == "lights_out" else "lights"
                while session.restart_start_phase != target and time.time() < deadline:
                    time.sleep(0.001)
                self.assertEqual(session.restart_start_phase, target)
                if click_phase == "lights_out":
                    time.sleep(0.02)
                accepted = queue_player_command_v261(session_id, {"restart_start": True})
                self.assertTrue(accepted["accepted"])
                worker.join(timeout=7)
                self.assertFalse(worker.is_alive())
                self.assertEqual(len(result), 1)
                return result[0], session.race_control_banner

        good, good_banner = run_case("manual-good-v460", "lights_out")
        self.assertEqual(good.start_delay_s, 0.0)
        self.assertEqual(good.start_car_id, "player-car")
        self.assertEqual(good_banner["title"], "BON DÉPART !")

        false_start, false_banner = run_case("manual-false-v460", "lights")
        self.assertEqual(false_start.start_delay_s, live_session.FALSE_START_PENALTY_S)
        self.assertEqual(false_start.start_car_id, "player-car")
        self.assertEqual(false_banner["title"], "FAUX DÉPART")

    def test_live_race_html_contains_accessible_race_control_banners(self):
        from pathlib import Path
        html_path = Path(live_session.__file__).with_name("race.html")
        html = html_path.read_text(encoding="utf-8")
        for marker in (
            'id="raceControlBanner"', 'aria-live="assertive"',
            'raceControlTitle', 'raceControlMessage',
            'race-control-banner.red-flag', 'race-control-banner.restart',
            'restartStartPanel', 'restartStartButton', 'start-light',
        ):
            self.assertIn(marker, html)


    def test_restart_weather_carries_last_generated_observation_without_forecast(self):
        report = live_session.prepare_live_weather_v298("Abu Dhabi", 5, 20270102)
        session = SimpleNamespace(weather_report=report)
        final_generated = live_session._observe_session_weather_v261(session, 5)
        first_restart = live_session._observe_session_weather_v261(session, 6)
        self.assertFalse(final_generated["carried_forward"])
        self.assertTrue(first_restart["carried_forward"])
        self.assertEqual(first_restart["lap"], 6)
        self.assertEqual(first_restart["source_lap"], 5)
        for key in ("condition", "air_temp_c", "track_temp_c", "humidity_pct",
                    "wind_kph", "track_wetness", "rainfall"):
            self.assertEqual(first_restart[key], final_generated[key])

    def wait_for_finish(self, session_id):
        deadline = time.time() + 180
        state = get_live_race_v261(session_id)
        while state["status"] in ("starting", "running") and time.time() < deadline:
            if state.get("waiting_for_player"):
                try:
                    queue_player_command_v261(session_id, {"continue": True})
                except ValueError:
                    # The live decision window may have closed between the snapshot
                    # and the command; fetch the next authoritative state instead.
                    pass
            time.sleep(0.03)
            state = get_live_race_v261(session_id)
        self.assertEqual(state["status"], "completed", state["error"])
        return state

    def test_live_18_car_session_applies_player_commands_and_finishes(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver

        def deterministic_engine(cars, config, *, event_source=None, lap_control_source=None):
            self.assertEqual(len(cars), 18)
            self.assertIsNotNone(lap_control_source)
            for lap in range(1, config.race_laps + 1):
                lap_control_source(lap, (), (), ())
            return SimpleNamespace(final_standings=[])

        with patch.object(live_session, "simulate_event_driven_race_v101",
                          side_effect=deterministic_engine):
            started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.1)
            sid = started["session_id"]
            accepted = queue_player_command_v261(
                sid, {"engine_mode": "Performance", "pit_compound": "Hard"}
            )
            self.assertTrue(accepted["accepted"])
            self.assertEqual(accepted["applies_on_lap"], 1)
            state = self.wait_for_finish(sid)

        self.assertEqual(state["status"], "completed", state["error"])
        self.assertEqual(len(started["circuit_affinity"]["drivers"]), 18)
        self.assertEqual(state["snapshot"]["lap"], state["race_laps"])
        self.assertFalse(state["snapshot"]["future_information_used"])
        self.assertFalse(state["snapshot"]["hidden_optima_accessed"])

    def test_validated_qualifying_order_is_passed_to_real_live_engine_unchanged(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        from V117.f1_season_plan_builder_v117 import build_season_plans_v117
        plans = build_season_plans_v117(dict(payload))
        abu_dhabi_plan = next(plan for plan in plans if plan.gp == "Abu Dhabi")
        prepared = prepare_grid_v92(abu_dhabi_plan.cars, "Abu Dhabi")
        expected = tuple(car.car_id for car in reversed(prepared.cars))
        payload["qualifying_order_car_ids"] = list(expected)
        captured = []

        def capture_engine(cars, config, *, event_source=None, lap_control_source=None):
            captured.append(tuple(car.car_id for car in cars))
            return SimpleNamespace(final_standings=[])

        with patch("V261.live_race_session_v261.simulate_event_driven_race_v101",
                   side_effect=capture_engine):
            started = start_live_race_v261(
                payload, "Abu Dhabi", driver, tick_seconds=0.1
            )
            state = self.wait_for_finish(started["session_id"])
        self.assertEqual(captured, [expected])
        self.assertTrue(started["starting_grid"]["applied"])
        self.assertEqual(
            [slot["car_id"] for slot in started["starting_grid"]["slots"]],
            list(expected),
        )
        self.assertEqual(
            [slot["position"] for slot in started["starting_grid"]["slots"]],
            list(range(1, 19)),
        )

    def test_invalid_qualifying_order_is_rejected_before_session_creation(self):
        payload = synthetic_complete_input()
        payload["qualifying_order_car_ids"] = ["DUPLICATE"] * 18
        driver = load_driver_profiles_v116()[0].driver
        with self.assertRaises(ValueError):
            start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.1)

    def test_live_race_applies_circuit_chrono_and_frozen_vehicle_gain_once(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        captured = []
        def capture_grid(cars, gp):
            prepared = prepare_grid_v92(cars, gp)
            captured.append((gp, prepared.cars))
            return prepared
        with patch("V261.live_race_session_v261.prepare_grid_v92", side_effect=capture_grid):
            started = start_live_race_v261(payload, "Hockenheim", driver, tick_seconds=0.1)
            self.assertTrue(started["vehicle_potential_applied"])
            self.assertEqual(started["vehicle_potential_source"], "V92/V120")
            self.wait_for_finish(started["session_id"])
        self.assertEqual(len(captured), 1)
        gp, prepared_cars = captured[0]
        self.assertEqual(gp, "Hockenheim")
        neutral = calculate_detailed_circuit_base_chrono_v132(gp)["base_chrono_s"]
        self.assertEqual(len(prepared_cars), 18)
        for car in prepared_cars:
            gain = calculate_team_gp_car_potential_v120(car.profile.team, gp)["car_gain_s_per_lap"]
            affinity_code = load_affinity_matrix_v316()[car.profile.driver][gp]
            self.assertAlmostEqual(car.base_lap_time_s, neutral - gain, places=9)


    def test_circuit_affinity_is_applied_automatically_once_before_v101(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        received = []
        prepared = []
        def capture_grid(cars, gp):
            result = prepare_grid_v92(cars, gp)
            prepared.extend(result.cars)
            return result
        def capture_engine(cars, config, *, event_source=None, lap_control_source=None):
            received.extend(cars)
            return SimpleNamespace(final_standings=[])
        with patch("V261.live_race_session_v261.prepare_grid_v92", side_effect=capture_grid), \
             patch("V261.live_race_session_v261.simulate_event_driven_race_v101", side_effect=capture_engine):
            started = start_live_race_v261(payload, "Mexico", driver, tick_seconds=0.1)
            finished = self.wait_for_finish(started["session_id"])
        matrix = load_affinity_matrix_v316()
        report = started["circuit_affinity"]
        self.assertTrue(report["applied"])
        self.assertEqual(report["application"], "three_equal_lap_thirds")
        self.assertTrue(report["per_lap_effect"])
        self.assertNotIn("circuit_lap_length_m", report)
        self.assertNotIn("applied_once_as_distance_rate", report)
        self.assertEqual(len(prepared), 18)
        self.assertEqual(len(received), 18)
        base = {car.profile.driver: car.base_lap_time_s for car in prepared}
        report_by_driver = {row["driver"]: row for row in report["drivers"]}
        self.assertEqual(set(report_by_driver), set(matrix))
        for car in received:
            delta = BARÈME[matrix[car.profile.driver]["Mexico"]]
            from V318.driver_chronometry_frozen_v318 import calculate_driver_gp_delta_v318
            expected_chrono = calculate_driver_gp_delta_v318(car.profile.driver, "Mexico")["chrono_delta_s_per_lap"]
            self.assertAlmostEqual(car.base_lap_time_s, base[car.profile.driver] + expected_chrono, places=12)
            self.assertAlmostEqual(car.circuit_affinity_delta_s_per_lap, delta, places=12)
            self.assertAlmostEqual(report_by_driver[car.profile.driver]["affinity_gain_s_per_lap"], delta, places=12)
            self.assertAlmostEqual(report_by_driver[car.profile.driver]["gain_per_third_s"] * 3, delta, places=12)
        self.assertEqual(report["driver_count"], 18)
        self.assertEqual(len(report["drivers"]), 18)


    def test_player_setup_payload_routes_live_race_through_v257_even_without_ai_toggle(self):
        payload = synthetic_complete_input()
        payload["player_setups_by_gp"] = {"marker": "human setup choices present"}
        driver = load_driver_profiles_v116()[0].driver
        from V117.f1_season_plan_builder_v117 import build_season_plans_v117
        plans = build_season_plans_v117(dict(synthetic_complete_input()))
        calls = []
        def prepare_v257(received):
            calls.append(received)
            return plans, {"version": "V257", "all_18_drivers_have_approved_race_setup_penalty": True}
        def capture_engine(cars, config, *, event_source=None, lap_control_source=None):
            return SimpleNamespace(final_standings=[])
        with patch("V257.opponent_ai_season_binding_v257.prepare_opponent_ai_season_v257", side_effect=prepare_v257), \
             patch("V261.live_race_session_v261.simulate_event_driven_race_v101", side_effect=capture_engine):
            started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.1)
            self.wait_for_finish(started["session_id"])
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0]["player_setups_by_gp"], payload["player_setups_by_gp"])
        self.assertTrue(started["opponent_ai"]["all_18_drivers_have_approved_race_setup_penalty"])

    def test_live_physics_snapshot_uses_latest_completed_lap(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        observed_laps = []
        def three_lap_engine(cars, config, *, event_source=None, lap_control_source=None):
            for lap in (1, 2, 3):
                observed_laps.append(lap)
                lap_control_source(lap, (), (), ())
            return SimpleNamespace(final_standings=[])
        with patch.object(live_session, "simulate_event_driven_race_v101", side_effect=three_lap_engine):
            started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.1)
            finished = self.wait_for_finish(started["session_id"])
        self.assertEqual(finished["status"], "completed")
        self.assertEqual(observed_laps, [1, 2, 3])
        self.assertEqual(finished["snapshot"]["current_lap"], finished["race_laps"])


    def test_continue_is_only_accepted_during_a_live_player_decision_window(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver

        def one_lap_engine(cars, config, *, event_source=None, lap_control_source=None):
            self.assertIsNotNone(lap_control_source)
            lap_control_source(1, (), (), ())
            return SimpleNamespace(final_standings=[])

        with patch.object(live_session, "simulate_event_driven_race_v101",
                          side_effect=one_lap_engine):
            started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.1)
            sid = started["session_id"]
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
            self.wait_for_finish(sid)

    def test_engineer_answers_only_from_completed_lap_observations(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver

        def one_observed_lap(cars, config, *, event_source=None, lap_control_source=None):
            self.assertIsNotNone(lap_control_source)
            lap_control_source(1, (), (), ())
            return SimpleNamespace(final_standings=[])

        observed_state = {
            "tyre_states": {"compound": "MEDIUM", "rubber_remaining_percent": 96.0,
                            "pit_stops": 0},
            "wear_percent": {"rubber_remaining": 96.0},
        }
        with patch.object(live_session, "_build_live_state",
                          return_value={"engineer_state": observed_state}), \
             patch.object(live_session, "simulate_event_driven_race_v101",
                          side_effect=one_observed_lap):
            started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.1)
            sid = started["session_id"]
            deadline = time.time() + 5
            answer = ask_race_engineer_v261(sid, "TYRES")
            while not answer.get("available") and time.time() < deadline:
                time.sleep(0.01)
                answer = ask_race_engineer_v261(sid, "TYRES")
            self.assertTrue(answer["available"])
            self.assertIn("tyre_states", answer["facts"])
            self.assertFalse(answer["forecast_invented"])
            self.assertFalse(answer["hidden_optima_accessed"])
            self.wait_for_finish(sid)

    def test_live_race_publishes_current_v292_weather_without_claiming_wet_physics(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        def one_lap_engine(cars, config, *, event_source=None, lap_control_source=None):
            lap_control_source(1, (), (), ())
            return SimpleNamespace(final_standings=[])
        with patch.object(live_session, "simulate_event_driven_race_v101", side_effect=one_lap_engine):
            started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.1)
            state = self.wait_for_finish(started["session_id"])
        weather = state["snapshot"]["engineer_state"]["weather_now"]
        self.assertEqual(weather["source_version"], "V292")
        self.assertEqual(weather["gp"], "Abu Dhabi")
        self.assertEqual(weather["lap"], 1)
        self.assertIn(weather["condition"], ("DRY", "TRANSITION", "INTERMEDIATE", "WET"))
        self.assertIn(weather["rainfall"], ("RAIN", "NONE"))
        self.assertFalse(weather["historical_observation"])
        self.assertFalse(weather["physics_applied"])
        self.assertFalse(state["snapshot"]["wet_race_enabled"])


    def test_live_rain_physics_requires_explicit_intensity_and_reaches_v101(self):
        from V292.procedural_race_weather_v292 import generate_race_weather_v292
        payload = synthetic_complete_input()
        payload["rounds"][0]["seed"] = 294315
        payload["live_rain_intensity"] = 0.6
        rainy_report = generate_race_weather_v292(
            "Abu Dhabi", 5, 294315, rain_override=True
        )
        captured = []

        def capture_engine(cars, config, *, event_source=None, lap_control_source=None):
            config.validate(cars)
            captured.append((tuple(cars), config))
            if lap_control_source is not None:
                lap_control_source(next(iter(config.rain_by_lap)), (), (), ())
            return SimpleNamespace(final_standings=[])

        with patch("V261.live_race_session_v261.prepare_live_weather_v298",
                   return_value=rainy_report):
            with patch("V261.live_race_session_v261.simulate_event_driven_race_v101",
                       side_effect=capture_engine):
                driver = load_driver_profiles_v116()[0].driver
                started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.1)
                state = self.wait_for_finish(started["session_id"])

        self.assertEqual(len(captured), 1)
        cars, config = captured[0]
        self.assertEqual(len(cars), 18)
        self.assertTrue(started["live_rain_physics"]["physics_applied"])
        self.assertTrue(state["snapshot"]["weather_physics_applied"])
        self.assertTrue(state["snapshot"]["wet_race_enabled"])
        self.assertTrue(config.rain_by_lap)
        config.validate(cars)

    def test_frozen_driver_chronometry_reaches_the_real_engine_grid_exactly_once(self):
        payload = synthetic_complete_input()
        payload["driver_chronometry_enabled"] = True
        driver = load_driver_profiles_v116()[0].driver
        received = []
        prepared_cars = []

        def capture_grid(cars, gp):
            prepared = prepare_grid_v92(cars, gp)
            prepared_cars.extend(prepared.cars)
            return prepared

        def capture_engine(cars, config, *, event_source=None, lap_control_source=None):
            received.extend(cars)
            return SimpleNamespace(final_standings=[])

        with patch("V261.live_race_session_v261.prepare_grid_v92", side_effect=capture_grid), \
             patch("V261.live_race_session_v261.simulate_event_driven_race_v101",
                   side_effect=capture_engine):
            started = start_live_race_v261(payload, "Hockenheim", driver, tick_seconds=0.1)
            state = self.wait_for_finish(started["session_id"])

        self.assertEqual(len(received), 18)
        self.assertTrue(started["driver_chronometry"]["applied"])
        from V318.driver_chronometry_frozen_v318 import calculate_driver_gp_delta_v318
        self.assertEqual(len(prepared_cars), 18)
        base_by_driver = {car.profile.driver: car.base_lap_time_s for car in prepared_cars}
        for car in received:
            calc = calculate_driver_gp_delta_v318(car.profile.driver, "Hockenheim")
            affinity_code = load_affinity_matrix_v316()[car.profile.driver]["Hockenheim"]
            self.assertAlmostEqual(
                car.base_lap_time_s, base_by_driver[car.profile.driver] + calc["chrono_delta_s_per_lap"], places=12
            )
            self.assertAlmostEqual(
                car.circuit_affinity_delta_s_per_lap, BARÈME[affinity_code], places=12,
            )
            self.assertAlmostEqual(
                car.circuit_affinity_delta_s_per_lap / 3.0 * 3.0,
                BARÈME[affinity_code], places=12,
            )
        self.assertEqual(state["status"], "completed")

    def test_frozen_driver_chronometry_is_always_on_and_visible_in_race_snapshot(self):
        driver = load_driver_profiles_v116()[0].driver
        for enabled in (False, True):
            payload = synthetic_complete_input()
            payload["driver_chronometry_enabled"] = enabled
            def one_lap(cars, config, *, event_source=None, lap_control_source=None):
                lap_control_source(1, (), (), ())
                return SimpleNamespace(final_standings=[])
            with patch.object(live_session, "simulate_event_driven_race_v101",
                              side_effect=one_lap):
                started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.1)
                self.assertTrue(started["driver_chronometry"]["applied"])
                self.assertEqual(started["driver_chronometry"]["version"], "V319")
                self.assertTrue(started["driver_chronometry"]["chronometry_applied_once_to_base_lap_time"])
                self.assertEqual(len(started["driver_chronometry"]["drivers"]), 18)
                self.wait_for_finish(started["session_id"])

    def test_legacy_driver_chronometry_flag_does_not_disable_frozen_calibration(self):
        driver = load_driver_profiles_v116()[0].driver
        payload = synthetic_complete_input()
        payload["driver_chronometry_enabled"] = False
        def one_lap(cars, config, *, event_source=None, lap_control_source=None):
            lap_control_source(1, (), (), ())
            return SimpleNamespace(final_standings=[])
        with patch.object(live_session, "simulate_event_driven_race_v101",
                          side_effect=one_lap):
            started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.1)
            self.assertTrue(started["driver_chronometry"]["applied"])
            self.assertEqual(started["driver_chronometry"]["version"], "V319")
            self.wait_for_finish(started["session_id"])

    def test_live_launch_rejects_v94_invalid_tyre_strategy_before_creating_session(self):
        driver = load_driver_profiles_v116()[0].driver

        invalid_cases = (
            ("single compound", lambda payload: [
                plan.update({"compound": "Medium"})
                for plan in payload["rounds"][0]["pit_plans"]
            ], "at least two slick compounds"),
            ("more than four race sets", lambda payload: payload["rounds"][0].update({
                "pit_plans": [
                    plan for plan in payload["rounds"][0]["pit_plans"]
                    if plan["driver"] != driver
                ] + [
                    {"driver": driver, "lap": lap, "compound": compound}
                    for lap, compound in ((1, "Soft"), (2, "Hard"), (3, "Soft"), (4, "Hard"))
                ]
            }), "maximum is 4"),
        )

        for label, mutate, message in invalid_cases:
            with self.subTest(strategy=label):
                payload = synthetic_complete_input()
                mutate(payload)
                sessions_before = set(live_session._SESSIONS)
                with self.assertRaisesRegex(ValueError, message):
                    start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.1)
                self.assertEqual(set(live_session._SESSIONS), sessions_before)

    def test_rejects_unknown_session_and_invalid_command(self):
        with self.assertRaises(KeyError):
            get_live_race_v261("missing")
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        def one_lap_engine(cars, config, *, event_source=None, lap_control_source=None):
            lap_control_source(1, (), (), ())
            return SimpleNamespace(final_standings=[])
        with patch.object(live_session, "simulate_event_driven_race_v101", side_effect=one_lap_engine):
            sid = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.1)["session_id"]
            with self.assertRaises(ValueError):
                queue_player_command_v261(sid, {"engine_mode": "CHEAT"})
            self.wait_for_finish(sid)


if __name__ == "__main__":
    unittest.main(verbosity=2)
