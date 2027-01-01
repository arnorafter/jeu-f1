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
from V158.f1_runtime_progress_recorder_v158 import RuntimeCarStateV158, RuntimeSnapshotV158
from V261 import live_race_session_v261 as live_session
from V261.live_race_session_v261 import (
    ask_race_engineer_v261, get_live_race_v261,
    queue_player_command_v261, start_live_race_v261,
)
from V373.incident_policy_v373 import (
    IncidentEventV373, IncidentKindV373, IncidentSeverityV373,
    PenaltyKindV373, RaceFlagV373,
)


def ingress_ids():
    return tuple(f"CAR-{i:02d}" for i in range(1, 19))


class LiveGrandPrixSessionV261Tests(unittest.TestCase):
    def test_live_race_screen_exposes_driver_and_circuit_time_impact(self):
        screen = (live_session.__file__.replace("live_race_session_v261.py", "race.html"))
        from pathlib import Path
        html = Path(screen).read_text(encoding="utf-8")
        for marker in ("driverChronoDelta", "driverAffinityGain", "driverNetDelta",
                       "impact.chrono_delta_s_per_lap", "impact.affinity_gain_s_per_lap",
                       "raceControlPanel", "raceControlFlag", "wheelAuditStatus", "wheelAuditReason", "wheel_track_audit", "incidentHistory",
                       "penaltyRows", "penaltyHistory", "stewardHistory", "raceControlHistory", 'role="alert"', "Direction de course"):
            self.assertIn(marker, html)

    def wait_for_finish(self, session_id):
        deadline = time.time() + 30
        state = get_live_race_v261(session_id)
        while state["status"] in ("starting", "running") and time.time() < deadline:
            time.sleep(0.03)
            state = get_live_race_v261(session_id)
        self.assertEqual(state["status"], "completed", state["error"])
        return state

    def test_incident_and_penalty_callback_is_connected_to_live_race_control(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        car_id = "CAR-01"
        event = IncidentEventV373(
            incident_id="V373-TEST-SPIN",
            lap=1,
            kind=IncidentKindV373.SPIN,
            severity=IncidentSeverityV373.SERIOUS,
            car_ids=(car_id,),
            driver_names=("Test Driver",),
            time_loss_by_car_s={car_id: 10.0},
            responsible_car_ids=(car_id,),
            penalty_by_car={car_id: PenaltyKindV373.TIME_10_SECONDS},
            retirement_car_ids=(),
            flag=RaceFlagV373.SAFETY_CAR,
            safety_car_clearance_laps=2,
            red_flag_required=False,
            reason="Test spin",
        )
        captured = {}

        def capture_engine(cars, config, *, event_context_source=None, lap_control_source=None, incident_effect_source=None, progress_snapshot_sink=None):
            captured["safety_car"] = event_context_source(1, (), (), ())
            captured["effects"] = incident_effect_source(1, (), (), ())
            captured["cars"] = tuple(car.car_id for car in cars)
            captured["progress_sink_connected"] = callable(progress_snapshot_sink)
            progress_snapshot_sink(0.5, tuple({
                "car_id": car.car_id, "lap": 1, "distance_m": 25.0,
                "speed_kmh": 180.0, "throttle_pct": 100.0,
                "brake_pct": 0.0, "lateral_error_m": 0.0,
                "lateral_offset_m": None,
            } for car in cars))
            return SimpleNamespace(final_standings=[])

        with patch(
            "V261.live_race_session_v261.generate_incidents_v373",
            return_value=(event,),
        ), patch(
            "V261.live_race_session_v261.simulate_event_driven_race_v101",
            side_effect=capture_engine,
        ):
            started = start_live_race_v261(
                payload, "Abu Dhabi", driver, tick_seconds=0.1
            )
            state = self.wait_for_finish(started["session_id"])

        session = live_session._SESSIONS[started["session_id"]]
        self.assertTrue(captured["safety_car"])
        self.assertEqual(len(captured["cars"]), 18)
        self.assertTrue(captured["progress_sink_connected"])
        self.assertEqual(len(session.segmented_progress_snapshots), 1)
        self.assertEqual(state["snapshot"]["segmented_progress"]["snapshot_count"], 1)
        self.assertEqual(state["snapshot"]["segmented_progress"]["car_sample_count"], 18)
        self.assertFalse(state["snapshot"]["segmented_progress"]["lateral_position_available"])
        self.assertEqual(session.current_race_control["flag"], RaceFlagV373.DOUBLE_YELLOW.value)
        self.assertTrue(session.current_race_control["safety_car_active"])
        self.assertEqual(session.incident_history[0]["event_id"], "V373-TEST-SPIN")
        self.assertEqual(session.penalty_states[car_id].pending_time_penalty_s, 0.0)
        self.assertEqual(captured["effects"][car_id]["time_loss_s"], 10.0)
        self.assertEqual(session.race_time_adjustments[car_id], 10.0)
        self.assertTrue(any(row["kind"] == "INCIDENT" for row in session.pending_flash_events))
        self.assertTrue(any(row["kind"] == "PENALTY" for row in session.pending_flash_events))
        self.assertTrue(any(row["action"] == "ISSUED" for row in session.penalty_history))
        self.assertTrue(any(row["action"] == "ADDED_TO_FINAL_TIME" for row in session.penalty_history))
        self.assertEqual(state["status"], "completed")

    def test_live_session_forwards_only_timestamped_physical_duel_audits(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        audit = {
            "attacker_id": "CAR-01", "defender_id": "CAR-02",
            "status": "PASS", "accepted": True, "checked_timestamps": 6,
            "wheel_audit": {"violation_count": 0, "sampled_rule_passed": True},
        }
        payload["duel_audits_by_lap"] = {1: (audit,), 2: ()}
        captured = []

        def capture_incidents(*, lap, seed, cars, adjacent_gaps_s=(), duel_pairs=(), thresholds=None):
            captured.append((lap, tuple(duel_pairs)))
            return ()

        observed_wheel_audit = []

        def capture_engine(cars, config, *, event_context_source=None, lap_control_source=None, incident_effect_source=None, progress_snapshot_sink=None):
            event_context_source(1, (), (), ())
            observed_wheel_audit.append(dict(
                live_session._SESSIONS[live_session._ACTIVE_SESSION].current_wheel_audit
            ))
            event_context_source(2, (), (), ())
            return SimpleNamespace(final_standings=[])

        with patch(
            "V261.live_race_session_v261.generate_incidents_v373",
            side_effect=capture_incidents,
        ), patch(
            "V261.live_race_session_v261.simulate_event_driven_race_v101",
            side_effect=capture_engine,
        ):
            started = start_live_race_v261(
                payload, "Abu Dhabi", driver, tick_seconds=0.1
            )
            self.wait_for_finish(started["session_id"])

        self.assertEqual(captured, [
            (1, (("CAR-01", "CAR-02"),)),
            (2, ()),
        ])
        self.assertEqual(observed_wheel_audit[0]["results"][0]["status"], "PASS")
        self.assertEqual(
            live_session._SESSIONS[started["session_id"]].current_wheel_audit["status"],
            "NO_ACTIVE_DUEL",
        )

    def test_live_session_generates_physical_duel_audit_from_per_lap_inputs(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        payload["physical_duel_inputs_by_lap"] = {1: {"explicit": "physical-input"}}
        generated = []
        audit = {
            "attacker_id": "CAR-01", "defender_id": "CAR-02",
            "status": "PASS", "accepted": True, "checked_timestamps": 4,
            "wheel_audit": {
                "violation_count": 0, "sampled_rule_passed": True,
                "checked_car_frames": 8,
            },
        }
        observed = []

        def capture_runtime(circuit, lap_inputs, *, known_car_ids):
            generated.append((circuit, lap_inputs, len(known_car_ids)))
            return (audit,)

        def capture_engine(cars, config, *, event_context_source=None,
                           lap_control_source=None, incident_effect_source=None,
                           progress_snapshot_sink=None):
            event_context_source(1, (), (), ())
            session = live_session._SESSIONS[live_session._ACTIVE_SESSION]
            observed.append(dict(session.current_wheel_audit))
            return SimpleNamespace(final_standings=[])

        with patch(
            "V261.live_race_session_v261.generate_live_physical_duel_audits_v459",
            side_effect=capture_runtime,
        ), patch(
            "V261.live_race_session_v261.simulate_event_driven_race_v101",
            side_effect=capture_engine,
        ):
            started = start_live_race_v261(
                payload, "Monza", driver, tick_seconds=0.1
            )
            self.wait_for_finish(started["session_id"])

        self.assertEqual(generated, [("Monza", {"explicit": "physical-input"}, 18)])
        self.assertEqual(observed[0]["status"], "ASSESSED")
        self.assertEqual(observed[0]["duels_checked"], 1)
        self.assertEqual(observed[0]["results"][0]["status"], "PASS")

    def test_invalid_physical_duel_inputs_do_not_fall_back_to_precomputed_audits(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        payload["physical_duel_inputs_by_lap"] = {1: None}
        payload["duel_audits_by_lap"] = {1: ({
            "attacker_id": "CAR-01", "defender_id": "CAR-02",
            "status": "PASS", "accepted": True, "checked_timestamps": 4,
            "wheel_audit": {"violation_count": 0, "sampled_rule_passed": True},
        },)}

        def capture_engine(cars, config, *, event_context_source=None,
                           lap_control_source=None, incident_effect_source=None,
                           progress_snapshot_sink=None):
            event_context_source(1, (), (), ())
            return SimpleNamespace(final_standings=[])

        with patch(
            "V261.live_race_session_v261.simulate_event_driven_race_v101",
            side_effect=capture_engine,
        ):
            started = start_live_race_v261(
                payload, "Monza", driver, tick_seconds=0.1
            )
            deadline = time.time() + 10
            state = get_live_race_v261(started["session_id"])
            while state["status"] in ("starting", "running") and time.time() < deadline:
                time.sleep(0.03)
                state = get_live_race_v261(started["session_id"])

        self.assertEqual(state["status"], "error")
        self.assertIn("V459", state["error"])

    def test_uncertain_collision_is_investigated_one_lap_then_ruled_racing_incident(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        car_ids = ("CAR-01", "CAR-02")
        event = IncidentEventV373(
            incident_id="V373-TEST-INVESTIGATION",
            lap=1,
            kind=IncidentKindV373.COLLISION,
            severity=IncidentSeverityV373.SEVERE,
            car_ids=car_ids,
            driver_names=("Driver A", "Driver B"),
            time_loss_by_car_s={"CAR-01": 12.0, "CAR-02": 12.0},
            responsible_car_ids=(),
            penalty_by_car={},
            retirement_car_ids=(),
            flag=RaceFlagV373.SAFETY_CAR,
            safety_car_clearance_laps=3,
            red_flag_required=False,
            reason="Contact sans faute immédiatement démontrable",
        )
        captured = {}

        def forced_collision(*, lap, seed, cars, adjacent_gaps_s=(), duel_pairs=(), thresholds=None):
            return (event,) if lap == 1 else ()

        def capture_engine(cars, config, *, event_context_source=None, lap_control_source=None, incident_effect_source=None, progress_snapshot_sink=None):
            event_context_source(1, (), (), ())
            captured["lap1"] = incident_effect_source(1, (), (), ())
            event_context_source(2, (), (), ())
            captured["lap2"] = incident_effect_source(2, (), (), ())
            return SimpleNamespace(final_standings=[])

        with patch(
            "V261.live_race_session_v261.generate_incidents_v373",
            side_effect=forced_collision,
        ), patch(
            "V261.live_race_session_v261.simulate_event_driven_race_v101",
            side_effect=capture_engine,
        ):
            started = start_live_race_v261(
                payload, "Abu Dhabi", driver, tick_seconds=0.1
            )
            self.wait_for_finish(started["session_id"])

        session = live_session._SESSIONS[started["session_id"]]
        self.assertEqual(session.incident_history[0]["investigation_status"], "UNDER_INVESTIGATION")
        self.assertEqual(session.incident_history[0]["decision_deadline_lap"], 2)
        self.assertEqual(session.steward_history[0]["action"], "UNDER_INVESTIGATION")
        self.assertEqual(session.steward_history[1]["action"], "DECIDED")
        self.assertEqual(session.steward_history[1]["outcome"], "RACING_INCIDENT")
        self.assertFalse(session.pending_investigations)
        self.assertTrue(any("INCIDENT UNDER INVESTIGATION" in row["message"] for row in session.pending_flash_events))
        self.assertTrue(any("INCIDENT DE COURSE" in row["message"] for row in session.pending_flash_events))

    def test_persistent_incident_damage_is_repaired_only_after_a_pit_stop(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        car_id = "CAR-01"
        event = IncidentEventV373(
            incident_id="V373-TEST-MECHANICAL-DAMAGE",
            lap=1,
            kind=IncidentKindV373.MECHANICAL_FAILURE,
            severity=IncidentSeverityV373.SERIOUS,
            car_ids=(car_id,),
            driver_names=("Test Driver",),
            time_loss_by_car_s={car_id: 15.0},
            responsible_car_ids=(),
            penalty_by_car={},
            retirement_car_ids=(),
            flag=RaceFlagV373.LOCAL_YELLOW,
            safety_car_clearance_laps=0,
            red_flag_required=False,
            reason="Défaillance réparable de test",
            damage_penalty_s_per_lap_by_car={car_id: 0.8},
            damage_laps_by_car={car_id: 4},
        )
        captured = {}

        def forced_mechanical(*, lap, seed, cars, adjacent_gaps_s=(), duel_pairs=(), thresholds=None):
            return (event,) if lap == 1 else ()

        def capture_engine(cars, config, *, event_context_source=None, lap_control_source=None, incident_effect_source=None, progress_snapshot_sink=None):
            event_context_source(1, (), (), ())
            captured["damage"] = incident_effect_source(1, (), (), ())
            pit_event = SimpleNamespace(car_id=car_id)
            event_context_source(2, (), (), (pit_event,))
            captured["repair"] = incident_effect_source(2, (), (), (pit_event,))
            return SimpleNamespace(final_standings=[])

        with patch(
            "V261.live_race_session_v261.generate_incidents_v373",
            side_effect=forced_mechanical,
        ), patch(
            "V261.live_race_session_v261.simulate_event_driven_race_v101",
            side_effect=capture_engine,
        ):
            started = start_live_race_v261(
                payload, "Abu Dhabi", driver, tick_seconds=0.1
            )
            self.wait_for_finish(started["session_id"])

        self.assertEqual(captured["damage"][car_id]["damage_penalty_s_per_lap"], 0.8)
        self.assertTrue(captured["repair"][car_id]["repair_damage"])
        session = live_session._SESSIONS[started["session_id"]]
        self.assertNotIn(car_id, session.damage_repair_pending)

    def test_red_flag_pauses_a_lap_restarts_on_grid_and_retires_involved_cars(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver

        def forced_pileup(*, lap, seed, cars, adjacent_gaps_s=(), duel_pairs=(), thresholds=None):
            if lap != 1:
                return ()
            a, b = cars[0], cars[1]
            return (IncidentEventV373(
                incident_id="V373-TEST-RED-FLAG",
                lap=1,
                kind=IncidentKindV373.COLLISION,
                severity=IncidentSeverityV373.VERY_SEVERE,
                car_ids=(a.car_id, b.car_id),
                driver_names=(a.driver, b.driver),
                time_loss_by_car_s={a.car_id: 18.0, b.car_id: 18.0},
                responsible_car_ids=(),
                penalty_by_car={},
                retirement_car_ids=(a.car_id, b.car_id),
                flag=RaceFlagV373.RED,
                safety_car_clearance_laps=0,
                red_flag_required=True,
                reason="Carambolage majeur de test",
            ),)

        with patch(
            "V261.live_race_session_v261.generate_incidents_v373",
            side_effect=forced_pileup,
        ):
            started = start_live_race_v261(
                payload, "Abu Dhabi", driver, tick_seconds=0.1
            )
            state = self.wait_for_finish(started["session_id"])

        session = live_session._SESSIONS[started["session_id"]]
        self.assertEqual(state["status"], "completed")
        self.assertEqual(len(state["final_classification"]), 18)
        retired = [row for row in state["final_classification"] if row["status"] == "RETIRED"]
        finished = [row for row in state["final_classification"] if row["status"] == "FINISHED"]
        self.assertEqual(len(retired), 2)
        self.assertEqual(len(finished), 16)
        self.assertEqual(session.red_flag_restart_consumed, {1})
        self.assertTrue(any(row["flag"] == "RED" for row in session.race_control_history))
        self.assertTrue(any(
            row["restart_procedure"] == "STANDING_GRID_START"
            and row["flag"] == "GREEN"
            for row in session.race_control_history
        ))
        self.assertTrue(any(
            row["action"] == "UNDER_INVESTIGATION" and row["deadline_lap"] == 3
            for row in session.steward_history
        ))
        self.assertTrue(any(
            row["action"] == "DECIDED" and row["outcome"] == "RACING_INCIDENT"
            for row in session.steward_history
        ))
        self.assertFalse(session.pending_investigations)

    def test_late_safety_car_extends_once_to_three_green_laps_and_compresses_the_field(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        from V117.f1_season_plan_builder_v117 import build_season_plans_v117
        plan = next(
            row for row in build_season_plans_v117(dict(payload))
            if row.gp == "Abu Dhabi"
        )
        scheduled_laps = plan.config.race_laps

        def forced_spin(*, lap, seed, cars, adjacent_gaps_s=(), duel_pairs=(), thresholds=None):
            if lap != scheduled_laps:
                return ()
            car = cars[0]
            return (IncidentEventV373(
                incident_id="V373-TEST-LATE-SPIN",
                lap=lap,
                kind=IncidentKindV373.SPIN,
                severity=IncidentSeverityV373.SERIOUS,
                car_ids=(car.car_id,),
                driver_names=(car.driver,),
                time_loss_by_car_s={car.car_id: 10.0},
                responsible_car_ids=(car.car_id,),
                penalty_by_car={car.car_id: PenaltyKindV373.TIME_10_SECONDS},
                retirement_car_ids=(),
                flag=RaceFlagV373.SAFETY_CAR,
                safety_car_clearance_laps=2,
                red_flag_required=False,
                reason="Tête-à-queue tardif de test",
            ),)

        from V373 import incident_enabled_race_engine_v373 as incident_engine
        with patch(
            "V261.live_race_session_v261.generate_incidents_v373",
            side_effect=forced_spin,
        ), patch.object(
            incident_engine,
            "safety_car_compression_adjustment_v373",
            wraps=incident_engine.safety_car_compression_adjustment_v373,
        ) as compression:
            started = start_live_race_v261(
                payload, "Abu Dhabi", driver, tick_seconds=0.1
            )
            state = self.wait_for_finish(started["session_id"])

        session = live_session._SESSIONS[started["session_id"]]
        self.assertEqual(state["status"], "completed")
        self.assertTrue(session.finish_extension_used)
        self.assertEqual(state["race_laps"], scheduled_laps + 5)
        self.assertEqual(session.weather_report["timeline_extension"]["method"], "HOLD_LAST_GENERATED_CONDITIONS")
        self.assertGreaterEqual(len(session.weather_report["timeline"]), state["race_laps"])
        self.assertFalse(state["snapshot"]["race_control"]["safety_car_active"])
        self.assertEqual(state["snapshot"]["race_control"]["flag"], "GREEN")
        self.assertTrue(any(
            row["restart_procedure"] == "BEHIND_SAFETY_CAR"
            for row in session.race_control_history
        ))
        self.assertGreaterEqual(compression.call_count, 17)

    def test_runs_real_18_car_race_and_applies_player_commands(self):
        payload = synthetic_complete_input()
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

        def capture_engine(cars, config, *, event_context_source=None, lap_control_source=None, incident_effect_source=None, progress_snapshot_sink=None):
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
        def capture_engine(cars, config, *, event_context_source=None, lap_control_source=None, incident_effect_source=None, progress_snapshot_sink=None):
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
        def capture_engine(cars, config, *, event_context_source=None, lap_control_source=None, incident_effect_source=None, progress_snapshot_sink=None):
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
            self.assertEqual(
                physics["safety_car"],
                snapshot["race_control"]["safety_car_active"] or snapshot["race_control"]["red_flag_active"],
            )
            # The classification intentionally publishes fuel rounded to 0.01 kg;
            # the physical ledger retains its higher-precision value.
            self.assertAlmostEqual(
                physics["fuel_after_kg"], snapshot["player"]["fuel_remaining_kg"], places=2
            )
        finally:
            # Always release the single-GP server slot, even if an assertion fails.
            self.wait_for_finish(sid)

    def test_continue_is_only_accepted_during_a_live_player_decision_window(self):
        payload = synthetic_complete_input()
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

    def test_live_race_publishes_current_v292_weather_without_claiming_wet_physics(self):
        payload = synthetic_complete_input()
        driver = load_driver_profiles_v116()[0].driver
        started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.5)
        sid = started["session_id"]
        deadline = time.time() + 5
        state = get_live_race_v261(sid)
        while not state["waiting_for_player"] and state["status"] == "running" and time.time() < deadline:
            time.sleep(0.01)
            state = get_live_race_v261(sid)
        try:
            self.assertTrue(state["waiting_for_player"], state["error"])
            weather = state["snapshot"]["weather"]
            self.assertEqual(weather["source_version"], "V292")
            self.assertEqual(weather["gp"], "Abu Dhabi")
            self.assertEqual(weather["lap"], state["current_lap"])
            self.assertIn(weather["condition"], ("DRY", "TRANSITION", "INTERMEDIATE", "WET"))
            self.assertIn(weather["rainfall"], ("RAIN", "NONE"))
            self.assertFalse(weather["historical_observation"])
            self.assertFalse(weather["physics_applied"])
            self.assertFalse(state["snapshot"]["wet_race_enabled"])
            answer = ask_race_engineer_v261(sid, "WEATHER")
            self.assertTrue(answer["available"])
            self.assertEqual(answer["facts"]["weather_now"]["lap"], state["current_lap"])
            self.assertEqual(answer["facts"]["rain_observed"], weather["rainfall"])
            self.assertFalse(answer["forecast_invented"])
        finally:
            self.wait_for_finish(sid)

    def test_live_rain_physics_requires_explicit_intensity_and_reaches_v101(self):
        from V292.procedural_race_weather_v292 import generate_race_weather_v292
        payload = synthetic_complete_input()
        payload["rounds"][0]["seed"] = 294315
        payload["live_rain_intensity"] = 0.6
        rainy_report = generate_race_weather_v292(
            "Abu Dhabi", 5, 294315, rain_override=True
        )
        captured = []

        def capture_engine(cars, config, *, event_context_source=None, lap_control_source=None, incident_effect_source=None, progress_snapshot_sink=None):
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

        def capture_engine(cars, config, *, event_context_source=None, lap_control_source=None, incident_effect_source=None, progress_snapshot_sink=None):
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
        payload = synthetic_complete_input()
        default_start = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.1)
        self.assertTrue(default_start["driver_chronometry"]["applied"])
        self.wait_for_finish(default_start["session_id"])
        enabled_payload = synthetic_complete_input()
        enabled_payload["driver_chronometry_enabled"] = True
        started = start_live_race_v261(enabled_payload, "Abu Dhabi", driver, tick_seconds=0.1)
        self.assertTrue(started["driver_chronometry"]["applied"])
        self.assertEqual(started["driver_chronometry"]["version"], "V319")
        self.assertTrue(started["driver_chronometry"]["chronometry_applied_once_to_base_lap_time"])
        finished = self.wait_for_finish(started["session_id"])
        self.assertTrue(finished["snapshot"]["driver_chronometry"]["applied"])
        self.assertEqual(finished["snapshot"]["driver_chronometry"]["version"], "V319")
        self.assertEqual(len(finished["snapshot"]["driver_chronometry"]["drivers"]), 18)

    def test_legacy_driver_chronometry_flag_does_not_disable_frozen_calibration(self):
        driver = load_driver_profiles_v116()[0].driver
        payload = synthetic_complete_input()
        payload["driver_chronometry_enabled"] = False
        started = start_live_race_v261(payload, "Abu Dhabi", driver, tick_seconds=0.1)
        self.assertTrue(started["driver_chronometry"]["applied"])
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

    def test_geometric_duel_publication_is_bound_to_the_live_session(self):
        sid = "V462-SESSION-TEST"
        session = live_session._Session(
            sid, "Monza", "Driver 1", "CAR-01", 60, 0.1, {}
        )
        session.status = "running"
        session.race_cars = tuple(SimpleNamespace(car_id=f"CAR-{i:02d}") for i in range(1, 19))
        live_session._SESSIONS[sid] = session
        result = SimpleNamespace(
            outcome="PASS_COMPLETED", attacker_car_id="CAR-02",
            defender_car_id="CAR-01", lap=4, window_id="MONZA-T1",
            exit_order_gap_s=0.42, entry_gap_s=-0.18,
            evidence={"entry_crossing": True, "exit_crossing": True},
        )
        try:
            published = live_session.publish_geometric_duel_results_v261(sid, (result,))
            self.assertEqual(published["accepted"], 1)
            self.assertEqual(
                session.pending_flash_events[0]["kind"], "OVERTAKE_CONFIRMED"
            )
            duplicate = live_session.publish_geometric_duel_results_v261(sid, (result,))
            self.assertEqual(duplicate["accepted"], 0)

            invalid = SimpleNamespace(**{
                **vars(result), "attacker_car_id": "CAR-19",
                "window_id": "MONZA-T2",
            })
            with self.assertRaisesRegex(ValueError, "outside this 18-car session"):
                live_session.publish_geometric_duel_results_v261(sid, (invalid,))

            beyond_distance = SimpleNamespace(**{
                **vars(result), "lap": 61, "window_id": "MONZA-T3",
            })
            with self.assertRaisesRegex(ValueError, "beyond the live race distance"):
                live_session.publish_geometric_duel_results_v261(sid, (beyond_distance,))

            session.status = "completed"
            with self.assertRaisesRegex(ValueError, "not accepting geometric duel results"):
                live_session.publish_geometric_duel_results_v261(sid, (result,))
        finally:
            live_session._SESSIONS.pop(sid, None)

    def test_v464_telemetry_ingress_is_bound_to_the_active_v261_session(self):
        from V155.f1_geometric_duel_resolution_v155 import (
            DriverDuelContextV155, PassingWindowGeometryV155,
        )
        sid = "V464-SESSION-TEST"
        session = live_session._Session(
            sid, "Monza", "Driver 1", "CAR-01", 60, 0.1, {}
        )
        session.status = "running"
        session.race_cars = tuple(SimpleNamespace(car_id=f"CAR-{i:02d}") for i in range(1, 19))
        live_session._SESSIONS[sid] = session
        try:
            ingress = live_session.create_live_duel_telemetry_ingress_v261(
                sid, circuit_length_m=5000.0,
                windows=(PassingWindowGeometryV155("MONZA-T1", 1000.0, 1060.0, 1.2),),
                driver_context={
                    car: DriverDuelContextV155(car, 80.0, 70.0)
                    for car in (f"CAR-{i:02d}" for i in range(1, 19))
                },
            )
            self.assertIs(session.duel_telemetry_ingress, ingress)
            self.assertEqual(session.snapshot["duel_telemetry"]["source"],
                             "V464_SYNCHRONIZED_INTRA_LAP_TELEMETRY")
            self.assertEqual(ingress.session_id, sid)
            self.assertEqual(ingress.car_ids, tuple(
                f"CAR-{i:02d}" for i in range(1, 19)
            ))
            frame = RuntimeSnapshotV158(1.0, tuple(
                RuntimeCarStateV158(car, 1, 100.0 + index, 180.0, 70.0, 0.0,
                                    lateral_offset_m=(-0.5 if index % 2 else 0.5))
                for index, car in enumerate(ingress.car_ids)
            ))
            processed = live_session.process_live_duel_telemetry_v261(sid, frame)
            self.assertTrue(processed["recorded"])
            self.assertFalse(processed["resolved"])
            self.assertEqual(len(ingress.recorder.build_stream().ticks), 18)
            session.status = "completed"
            with self.assertRaisesRegex(ValueError, "not accepting duel telemetry"):
                live_session.process_live_duel_telemetry_v261(sid, frame)
            with self.assertRaisesRegex(ValueError, "active live race"):
                live_session.create_live_duel_telemetry_ingress_v261(
                    sid, circuit_length_m=5000.0,
                    windows=(PassingWindowGeometryV155("MONZA-T1", 1000.0, 1060.0, 1.2),),
                    driver_context={
                        car: DriverDuelContextV155(car, 80.0, 70.0)
                        for car in (f"CAR-{i:02d}" for i in range(1, 19))
                    },
                )
        finally:
            live_session._SESSIONS.pop(sid, None)

    def test_v464_resolves_and_publishes_a_two_car_pass_through_live_session(self):
        from V155.f1_geometric_duel_resolution_v155 import (
            DriverDuelContextV155, PassingWindowGeometryV155,
        )
        sid = "V464-LIVE-PASS-TEST"
        session = live_session._Session(
            sid, "Monza", "Driver 1", "CAR-01", 60, 0.1, {}
        )
        session.status = "running"
        session.race_cars = tuple(
            SimpleNamespace(car_id=f"CAR-{i:02d}") for i in range(1, 19)
        )
        live_session._SESSIONS[sid] = session
        try:
            ingress = live_session.create_live_duel_telemetry_ingress_v261(
                sid, circuit_length_m=5000.0,
                windows=(PassingWindowGeometryV155("MONZA-T1", 1000.0, 1060.0, 1.2),),
                driver_context={
                    car: DriverDuelContextV155(car, 80.0, 70.0)
                    for car in ingress_ids()
                },
            )
            for step in range(32):
                timestamp = 8.0 + 0.25 * step
                rows = []
                for car in ingress.car_ids:
                    if car == "CAR-01":
                        distance = 900.0 + 30.0 * (timestamp - 8.0)
                        speed = 108.0
                    elif car == "CAR-02":
                        attack_start = 8.0 + (1000.0 - 870.0) / 30.0
                        if timestamp > attack_start:
                            distance = 1000.0 + 70.0 * (timestamp - attack_start)
                            speed = 252.0
                        else:
                            distance = 870.0 + 30.0 * (timestamp - 8.0)
                            speed = 108.0
                    else:
                        distance = 100.0 + 5.0 * (timestamp - 8.0)
                        speed = 18.0
                    rows.append(RuntimeCarStateV158(
                        car, 1, distance, speed, 80.0, 0.0, 0.5
                    ))
                result = live_session.process_live_duel_telemetry_v261(
                    sid, RuntimeSnapshotV158(timestamp, tuple(rows)),
                    resolve=(step == 31),
                )
            self.assertEqual(result["resolution"]["duels_resolved"], 1)
            self.assertEqual(result["resolution"]["signals_validated"], 1)
            self.assertEqual(result["resolution"]["publish_result"]["accepted"], 1)
            self.assertEqual(session.pending_flash_events[0]["kind"], "OVERTAKE_CONFIRMED")
        finally:
            live_session._SESSIONS.pop(sid, None)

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

    def test_live_snapshot_fails_closed_without_spatial_telemetry(self):
        source = (live_session.__file__)
        from pathlib import Path
        content = Path(source).read_text(encoding="utf-8")
        self.assertIn("duel_audits_by_lap", content)
        self.assertIn("normalize_duel_audits_v458", content)
        self.assertIn("ONE_WHEEL_OUT_TOLERATED_TWO_OR_MORE_VIOLATION", content)
