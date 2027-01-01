import unittest
from dataclasses import replace

from incident_policy_v373 import (
    CarIncidentContextV373,
    IncidentKindV373,
    IncidentSeverityV373,
    IncidentThresholdsV373,
    PenaltyKindV373,
    PenaltyStateV373,
    RaceFlagV373,
    RestartProcedureV373,
    apply_penalty_v373,
    advance_penalty_v373,
    decide_race_control_v373,
    generate_incidents_v373,
    collision_penalties_v373,
    time_penalty_due_at_pit_v373,
    SAFETY_CAR_GAP_RETENTION_V373,
    SAFETY_CAR_MINIMUM_GAP_S_V373,
    STANDING_GRID_RESTART_GAP_S_V373,
    safety_car_compression_adjustment_v373,
    safety_car_order_adjustments_v373,
)


def contexts(lap=1, *, wear=0.2, engine=0.1, crew=70, rain=0.0, traffic=0.0):
    return tuple(
        CarIncidentContextV373(
            car_id=f"CAR-{i:02d}", driver=f"Driver {i}", lap=lap,
            tyre_wear=wear, engine_risk=engine, crew_skill=crew,
            pace_variation_s=0.2, rain_intensity=rain,
            traffic_intensity=traffic,
        )
        for i in range(1, 19)
    )


class V373ThresholdTests(unittest.TestCase):
    def test_default_thresholds_are_numeric_and_validated(self):
        values = IncidentThresholdsV373()
        values.validate()
        self.assertAlmostEqual(values.close_battle_gap_s, 0.65)
        self.assertAlmostEqual(values.worn_tyre_threshold, 0.75)
        self.assertAlmostEqual(values.critical_tyre_threshold, 0.88)
        self.assertEqual(values.spin_clearance_laps, 2)
        self.assertEqual(values.collision_clearance_laps, 3)

    def test_seeded_incident_generation_is_repeatable(self):
        inputs = contexts(8)
        first = generate_incidents_v373(lap=8, seed=2027, cars=inputs)
        second = generate_incidents_v373(lap=8, seed=2027, cars=inputs)
        self.assertEqual(first, second)

    def test_incident_generation_changes_with_seed(self):
        inputs = contexts(8)
        thresholds = IncidentThresholdsV373(
            driver_error_rate=0.50, off_track_rate=0.0, spin_rate=0.0,
            mechanical_failure_rate=0.0,
        )
        first = generate_incidents_v373(lap=8, seed=2027, cars=inputs, thresholds=thresholds)
        second = generate_incidents_v373(lap=8, seed=2028, cars=inputs, thresholds=thresholds)
        self.assertNotEqual(first, second)

    def test_one_driver_error_has_warning_and_time_loss(self):
        t = IncidentThresholdsV373(
            driver_error_rate=1.0, off_track_rate=0.0, spin_rate=0.0,
            mechanical_failure_rate=0.0,
        )
        events = generate_incidents_v373(lap=1, seed=1, cars=contexts(1), thresholds=t)
        self.assertEqual(len(events), 18)
        self.assertTrue(all(x.kind is IncidentKindV373.DRIVER_ERROR for x in events))
        self.assertTrue(all(x.penalty_by_car and next(iter(x.penalty_by_car.values())) is PenaltyKindV373.WARNING for x in events))
        self.assertTrue(all(1.5 <= next(iter(x.time_loss_by_car_s.values())) <= 3.5 for x in events))

    def test_spin_uses_safety_car_and_two_lap_clearance(self):
        t = IncidentThresholdsV373(
            driver_error_rate=0.0, off_track_rate=0.0, spin_rate=1.0,
            mechanical_failure_rate=0.0, spin_retirement_probability=0.0,
        )
        events = generate_incidents_v373(lap=2, seed=4, cars=contexts(2), thresholds=t)
        self.assertTrue(all(x.kind is IncidentKindV373.SPIN for x in events))
        self.assertTrue(all(x.flag is RaceFlagV373.SAFETY_CAR for x in events))
        self.assertTrue(all(x.safety_car_clearance_laps == 2 for x in events))

    def test_lap_time_gap_alone_never_creates_a_collision(self):
        t = IncidentThresholdsV373(
            driver_error_rate=0.0, off_track_rate=0.0, spin_rate=0.0,
            mechanical_failure_rate=0.0, close_battle_collision_rate=1.0,
        )
        close = generate_incidents_v373(
            lap=3, seed=4, cars=contexts(3),
            adjacent_gaps_s=(("CAR-01", "CAR-02", 0.01),), thresholds=t,
        )
        self.assertEqual(close, ())

    def test_default_gameplay_never_simulates_duel_collisions(self):
        defaults = IncidentThresholdsV373()
        self.assertEqual(defaults.close_battle_collision_rate, 0.0)
        events = generate_incidents_v373(
            lap=3, seed=4, cars=contexts(3),
            duel_pairs=(("CAR-01", "CAR-02"),),
        )
        self.assertFalse(any(event.kind is IncidentKindV373.COLLISION for event in events))

    def test_explicit_active_duel_pair_can_create_collision(self):
        t = IncidentThresholdsV373(
            driver_error_rate=0.0, off_track_rate=0.0, spin_rate=0.0,
            mechanical_failure_rate=0.0, close_battle_collision_rate=1.0,
        )
        events = generate_incidents_v373(
            lap=3, seed=4, cars=contexts(3),
            duel_pairs=(("CAR-01", "CAR-02"),), thresholds=t,
        )
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].kind, IncidentKindV373.COLLISION)
        self.assertEqual(set(events[0].car_ids), {"CAR-01", "CAR-02"})
        self.assertEqual(events[0].responsible_car_ids, ())
        self.assertEqual(dict(events[0].penalty_by_car), {})

    def test_invalid_or_duplicate_duel_pairs_are_rejected(self):
        with self.assertRaises(ValueError):
            generate_incidents_v373(
                lap=3, seed=4, cars=contexts(3),
                duel_pairs=(("CAR-01", "UNKNOWN"),),
            )
        with self.assertRaises(ValueError):
            generate_incidents_v373(
                lap=3, seed=4, cars=contexts(3),
                duel_pairs=(("CAR-01", "CAR-02"), ("CAR-02", "CAR-01")),
            )

    def test_collision_fault_requires_a_separately_observed_driver_error(self):
        t = IncidentThresholdsV373(
            driver_error_rate=1.0, off_track_rate=0.0, spin_rate=0.0,
            mechanical_failure_rate=0.0, close_battle_collision_rate=1.0,
        )
        events = generate_incidents_v373(
            lap=3, seed=4, cars=contexts(3),
            adjacent_gaps_s=(("CAR-01", "CAR-02", 0.20),),
            duel_pairs=(("CAR-01", "CAR-02"),), thresholds=t,
        )
        collision = next(event for event in events if event.kind is IncidentKindV373.COLLISION)
        self.assertEqual(set(collision.responsible_car_ids), {"CAR-01", "CAR-02"})
        expected = collision_penalties_v373(
            responsible_car_ids=collision.responsible_car_ids,
            retirement_car_ids=collision.retirement_car_ids,
            red_flag_required=collision.red_flag_required,
        )
        self.assertEqual(collision.penalty_by_car, expected)

    def test_risk_context_is_bounded_and_validation_rejects_bad_inputs(self):
        bad = CarIncidentContextV373(
            "CAR-X", "Driver X", 1, 1.2, 0.0, 70, 0.0, 0.0, 0.0
        )
        with self.assertRaisesRegex(ValueError, "tyre_wear"):
            bad.validate()


class V373RaceControlTests(unittest.TestCase):
    def test_causing_an_opponents_retirement_escalates_to_stop_go(self):
        self.assertEqual(
            collision_penalties_v373(
                responsible_car_ids=("A",), retirement_car_ids=("B",)
            ),
            {"A": PenaltyKindV373.STOP_GO_10_SECONDS},
        )

    def test_shared_fault_only_aggravates_the_driver_whose_opponent_retires(self):
        self.assertEqual(
            collision_penalties_v373(
                responsible_car_ids=("A", "B"), retirement_car_ids=("B",)
            ),
            {
                "A": PenaltyKindV373.STOP_GO_10_SECONDS,
                "B": PenaltyKindV373.TIME_10_SECONDS,
            },
        )

    def test_red_flag_collision_escalates_each_responsible_driver_to_stop_go(self):
        self.assertEqual(
            collision_penalties_v373(
                responsible_car_ids=("A", "B"), retirement_car_ids=("A", "B"),
                red_flag_required=True,
            ),
            {
                "A": PenaltyKindV373.STOP_GO_10_SECONDS,
                "B": PenaltyKindV373.STOP_GO_10_SECONDS,
            },
        )

    def test_safety_car_order_enforcement_prevents_on_track_overtakes(self):
        additions = safety_car_order_adjustments_v373(
            car_order=("A", "B", "C"),
            crossing_times_s={"A": 100.0, "B": 99.9, "C": 100.3},
        )
        self.assertAlmostEqual(additions["A"], 0.0)
        self.assertAlmostEqual(additions["B"], 0.35)
        self.assertAlmostEqual(additions["C"], 0.2)
        adjusted = {
            "A": 100.0 + additions["A"],
            "B": 99.9 + additions["B"],
            "C": 100.3 + additions["C"],
        }
        self.assertLess(adjusted["A"], adjusted["B"])
        self.assertLess(adjusted["B"], adjusted["C"])
        self.assertAlmostEqual(adjusted["B"] - adjusted["A"], 0.25)
        self.assertAlmostEqual(adjusted["C"] - adjusted["B"], 0.25)

    def test_safety_car_compresses_gaps_without_creating_an_overtake(self):
        self.assertAlmostEqual(SAFETY_CAR_GAP_RETENTION_V373, 0.35)
        self.assertAlmostEqual(SAFETY_CAR_MINIMUM_GAP_S_V373, 0.25)
        self.assertAlmostEqual(STANDING_GRID_RESTART_GAP_S_V373, 0.25)
        reduction = safety_car_compression_adjustment_v373(
            gap_before_s=10.0, current_crossing_gap_s=12.0,
            car_lap_time_s=100.0, leader_lap_time_s=90.0,
        )
        self.assertAlmostEqual(reduction, 8.5)
        capped = safety_car_compression_adjustment_v373(
            gap_before_s=0.1, current_crossing_gap_s=2.0,
            car_lap_time_s=91.0, leader_lap_time_s=90.0,
        )
        self.assertAlmostEqual(capped, 1.0)

    def test_weather_alone_never_creates_a_red_flag(self):
        wet_contexts = tuple(replace(row, rain_intensity=1.0) for row in contexts(5))
        t = IncidentThresholdsV373(
            driver_error_rate=0.0, off_track_rate=0.0, spin_rate=0.0,
            mechanical_failure_rate=0.0, close_battle_collision_rate=0.0,
        )
        events = generate_incidents_v373(
            lap=5, seed=99, cars=wet_contexts, thresholds=t,
        )
        self.assertFalse(any(event.red_flag_required for event in events))
        control = decide_race_control_v373(
            lap=5, incidents=events, safety_car_until_lap=0, red_flag_until_lap=0,
        )
        self.assertFalse(control.red_flag_active)
        self.assertEqual(control.flag, RaceFlagV373.GREEN)

    def test_safety_car_releases_after_incident_clearance_lap(self):
        from incident_policy_v373 import IncidentEventV373
        event = IncidentEventV373(
            "SC-1", 5, IncidentKindV373.SPIN, IncidentSeverityV373.SERIOUS,
            ("CAR-01",), ("Driver 1",), {"CAR-01": 10.0}, ("CAR-01",),
            {"CAR-01": PenaltyKindV373.TIME_10_SECONDS}, (),
            RaceFlagV373.SAFETY_CAR, 2, False, "Spin",
        )
        active = decide_race_control_v373(
            lap=5, incidents=(event,), safety_car_until_lap=4, red_flag_until_lap=0
        )
        self.assertTrue(active.safety_car_active)
        self.assertEqual(active.flag, RaceFlagV373.DOUBLE_YELLOW)
        released = decide_race_control_v373(
            lap=7, incidents=(), safety_car_until_lap=6, red_flag_until_lap=0,
            previous_safety_car_active=True,
        )
        self.assertFalse(released.safety_car_active)
        self.assertEqual(released.flag, RaceFlagV373.GREEN)
        self.assertEqual(released.restart_procedure, RestartProcedureV373.BEHIND_SAFETY_CAR)

    def test_red_flag_uses_standing_grid_restart_and_overrides_safety_car(self):
        decision = decide_race_control_v373(
            lap=10, incidents=(), safety_car_until_lap=15, red_flag_until_lap=10
        )
        self.assertTrue(decision.red_flag_active)
        self.assertFalse(decision.safety_car_active)
        self.assertEqual(decision.flag, RaceFlagV373.RED)
        self.assertEqual(decision.restart_procedure, RestartProcedureV373.STANDING_GRID_START)

    def test_local_yellow_does_not_deploy_safety_car(self):
        from incident_policy_v373 import IncidentEventV373
        event = IncidentEventV373(
            "Y-1", 2, IncidentKindV373.OFF_TRACK, IncidentSeverityV373.MODERATE,
            ("CAR-01",), ("Driver 1",), {"CAR-01": 5.0}, ("CAR-01",),
            {"CAR-01": PenaltyKindV373.TIME_5_SECONDS}, (),
            RaceFlagV373.LOCAL_YELLOW, 0, False, "Off track",
        )
        decision = decide_race_control_v373(
            lap=2, incidents=(event,), safety_car_until_lap=0, red_flag_until_lap=0
        )
        self.assertEqual(decision.flag, RaceFlagV373.LOCAL_YELLOW)
        self.assertFalse(decision.safety_car_active)


class V373PenaltyTests(unittest.TestCase):
    def test_every_third_warning_adds_five_seconds_without_reset(self):
        state = PenaltyStateV373()
        for _ in range(2):
            state = apply_penalty_v373(state, PenaltyKindV373.WARNING)
        self.assertEqual(state.pending_time_penalty_s, 0)
        state = apply_penalty_v373(state, PenaltyKindV373.WARNING)
        self.assertEqual(state.warning_count, 3)
        self.assertEqual(state.pending_time_penalty_s, 5)
        for _ in range(3):
            state = apply_penalty_v373(state, PenaltyKindV373.WARNING)
        self.assertEqual(state.warning_count, 6)
        self.assertEqual(state.pending_time_penalty_s, 10)

    def test_time_penalties_accumulate_and_are_due_at_next_pit(self):
        state = apply_penalty_v373(PenaltyStateV373(), PenaltyKindV373.TIME_5_SECONDS)
        state = apply_penalty_v373(state, PenaltyKindV373.TIME_10_SECONDS)
        self.assertEqual(time_penalty_due_at_pit_v373(state), 15)

    def test_drive_through_deadline_counts_only_green_laps(self):
        state = apply_penalty_v373(PenaltyStateV373(), PenaltyKindV373.DRIVE_THROUGH)
        state = advance_penalty_v373(state, green_lap=False)
        self.assertEqual(state.remaining_green_laps, 3)
        state = advance_penalty_v373(state, green_lap=True)
        self.assertEqual(state.remaining_green_laps, 2)
        state = advance_penalty_v373(state, green_lap=True)
        self.assertEqual(state.remaining_green_laps, 1)
        state = advance_penalty_v373(state, green_lap=True)
        self.assertTrue(state.disqualified)

    def test_pit_service_clears_drive_through_or_stop_go(self):
        state = apply_penalty_v373(PenaltyStateV373(), PenaltyKindV373.STOP_GO_10_SECONDS)
        state = advance_penalty_v373(state, green_lap=False, pit_stop_served=True)
        self.assertFalse(state.pending_stop_go)
        self.assertEqual(state.remaining_green_laps, 0)
        self.assertFalse(state.disqualified)


if __name__ == "__main__":
    unittest.main(verbosity=2)
