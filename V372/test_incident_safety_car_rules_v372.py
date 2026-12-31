import unittest

from incident_safety_car_rules_v372 import (
    CollisionOutcome,
    CornerSpaceDecisionV372,
    DriverIncidentEvidenceV372,
    InvestigationComplexity,
    OffTrackOvertakeStateV372,
    PenaltyKind,
    PenaltySeverity,
    RestartProcedure,
    RuleBreach,
    TrackFlag,
    TrackHazardClass,
    adjudicate_collision_v372,
    accumulated_time_penalty_seconds_v372,
    can_overtake_under_safety_car_v372,
    decide_neutralization_v372,
    decision_is_final_v372,
    defensive_move_is_illegal_v372,
    corner_space_duty_v372,
    investigation_deadline_laps_v372,
    off_track_overtake_penalty_due_v372,
    penalty_deadline_laps_to_decrement_v372,
    penalty_for_severity_v372,
    plan_safety_car_restart_v372,
    race_may_finish_v372,
    safety_car_can_withdraw_v372,
    time_penalty_disposition_v372,
    warning_penalty_due_v372,
)


class V372NeutralizationTests(unittest.TestCase):
    def test_clear_track_is_green(self):
        result = decide_neutralization_v372(TrackHazardClass.CLEAR)
        self.assertEqual(result.flag, TrackFlag.GREEN)
        self.assertFalse(result.safety_car_required)

    def test_limited_local_hazard_is_local_yellow(self):
        result = decide_neutralization_v372(TrackHazardClass.LOCAL_LIMITED)
        self.assertEqual(result.flag, TrackFlag.LOCAL_YELLOW)
        self.assertFalse(result.safety_car_required)
        self.assertTrue(result.speed_reduction_required)
        self.assertTrue(result.overtaking_prohibited_in_affected_sector)

    def test_high_danger_is_double_yellow_and_safety_car(self):
        result = decide_neutralization_v372(TrackHazardClass.HIGH_DANGER)
        self.assertEqual(result.flag, TrackFlag.DOUBLE_YELLOW)
        self.assertTrue(result.safety_car_required)
        self.assertTrue(result.speed_reduction_required)
        self.assertTrue(result.overtaking_prohibited_in_affected_sector)
        self.assertEqual(result.restart_procedure, RestartProcedure.BEHIND_SAFETY_CAR)

    def test_red_flag_requires_full_stop_and_standing_restart(self):
        result = decide_neutralization_v372(TrackHazardClass.RED_FLAG_REQUIRED)
        self.assertEqual(result.flag, TrackFlag.RED)
        self.assertTrue(result.race_stopped)
        self.assertEqual(result.restart_procedure, RestartProcedure.STANDING_GRID_START)

    def test_weather_alone_cannot_trigger_red(self):
        with self.assertRaisesRegex(ValueError, "weather alone"):
            decide_neutralization_v372(TrackHazardClass.RED_FLAG_REQUIRED, weather_only=True)

    def test_safety_car_withdrawal_has_no_minimum_lap_count(self):
        self.assertTrue(safety_car_can_withdraw_v372(track_safe=True))
        self.assertFalse(safety_car_can_withdraw_v372(track_safe=False))

    def test_overtaking_only_when_race_control_authorizes_repositioning(self):
        self.assertFalse(can_overtake_under_safety_car_v372())
        self.assertTrue(can_overtake_under_safety_car_v372(race_control_repositioning_authorized=True))


class V372RestartTests(unittest.TestCase):
    def test_restart_with_three_or_more_laps_remaining_is_not_extended(self):
        result = plan_safety_car_restart_v372(scheduled_finish_lap=60, restart_lap=57)
        self.assertFalse(result.extension_granted)
        self.assertEqual(result.target_finish_lap, 60)

    def test_restart_at_lap_58_adds_one_lap_to_finish_at_61(self):
        result = plan_safety_car_restart_v372(scheduled_finish_lap=60, restart_lap=58)
        self.assertTrue(result.extension_granted)
        self.assertEqual(result.target_finish_lap, 61)

    def test_restart_at_lap_59_adds_two_laps_to_finish_at_62(self):
        result = plan_safety_car_restart_v372(scheduled_finish_lap=60, restart_lap=59)
        self.assertTrue(result.extension_granted)
        self.assertEqual(result.target_finish_lap, 62)

    def test_restart_at_lap_60_adds_three_laps_to_finish_at_63(self):
        result = plan_safety_car_restart_v372(scheduled_finish_lap=60, restart_lap=60)
        self.assertTrue(result.extension_granted)
        self.assertEqual(result.target_finish_lap, 63)

    def test_second_safety_car_does_not_grant_another_extension(self):
        result = plan_safety_car_restart_v372(
            scheduled_finish_lap=60,
            restart_lap=60,
            extension_already_used=True,
            existing_extension_target_lap=63,
        )
        self.assertFalse(result.extension_granted)
        self.assertFalse(result.additional_extension_allowed)
        self.assertEqual(result.target_finish_lap, 63)

    def test_race_cannot_finish_while_safety_car_is_active(self):
        self.assertFalse(race_may_finish_v372(safety_car_active=True))
        self.assertTrue(race_may_finish_v372(safety_car_active=False))


class V372PenaltyTests(unittest.TestCase):
    def test_penalty_severity_mapping(self):
        expected = {
            PenaltySeverity.LIGHT: (PenaltyKind.WARNING, 0),
            PenaltySeverity.MODERATE: (PenaltyKind.TIME_5_SECONDS, 5),
            PenaltySeverity.SERIOUS: (PenaltyKind.TIME_10_SECONDS, 10),
            PenaltySeverity.SEVERE: (PenaltyKind.DRIVE_THROUGH, 0),
            PenaltySeverity.VERY_SEVERE: (PenaltyKind.STOP_GO_10_SECONDS, 10),
        }
        for severity, result in expected.items():
            with self.subTest(severity=severity):
                penalty = penalty_for_severity_v372(severity)
                self.assertEqual((penalty.kind, penalty.time_seconds), result)

    def test_three_warnings_trigger_one_five_second_penalty(self):
        self.assertTrue(warning_penalty_due_v372(warning_count=3))
        self.assertFalse(warning_penalty_due_v372(
            warning_count=3, five_second_warning_penalty_already_applied=True
        ))
        self.assertFalse(warning_penalty_due_v372(warning_count=2))

    def test_time_penalty_is_served_at_pit_or_added_to_final_time(self):
        self.assertEqual(
            time_penalty_disposition_v372(can_serve_at_next_pit_stop=True),
            "SERVE_AT_NEXT_PIT_STOP",
        )
        self.assertEqual(
            time_penalty_disposition_v372(can_serve_at_next_pit_stop=False),
            "ADD_TO_FINAL_TIME",
        )

    def test_drive_through_and_stop_go_have_three_green_lap_deadline(self):
        self.assertEqual(penalty_for_severity_v372(PenaltySeverity.SEVERE).service_deadline_green_laps, 3)
        self.assertEqual(penalty_for_severity_v372(PenaltySeverity.VERY_SEVERE).service_deadline_green_laps, 3)

    def test_safety_car_and_red_flag_suspend_penalty_deadline(self):
        self.assertEqual(penalty_deadline_laps_to_decrement_v372(
            remaining_green_laps=3, safety_car_active=True, red_flag_active=False
        ), 3)
        self.assertEqual(penalty_deadline_laps_to_decrement_v372(
            remaining_green_laps=3, safety_car_active=False, red_flag_active=True
        ), 3)
        self.assertEqual(penalty_deadline_laps_to_decrement_v372(
            remaining_green_laps=3, safety_car_active=False, red_flag_active=False
        ), 2)

    def test_time_penalties_accumulate(self):
        penalties = (
            penalty_for_severity_v372(PenaltySeverity.MODERATE),
            penalty_for_severity_v372(PenaltySeverity.SERIOUS),
        )
        self.assertEqual(accumulated_time_penalty_seconds_v372(penalties), 15)

    def test_stop_go_is_not_added_to_final_time_penalty_total(self):
        penalties = (
            penalty_for_severity_v372(PenaltySeverity.MODERATE),
            penalty_for_severity_v372(PenaltySeverity.VERY_SEVERE),
        )
        self.assertEqual(accumulated_time_penalty_seconds_v372(penalties), 5)


class V372StewardingTests(unittest.TestCase):
    def test_single_responsible_driver_is_identified(self):
        result = adjudicate_collision_v372(
            DriverIncidentEvidenceV372("A", (RuleBreach.UNSAFE_REJOIN,), PenaltySeverity.MODERATE),
            DriverIncidentEvidenceV372("B", ()),
        )
        self.assertEqual(result.outcome, CollisionOutcome.DRIVER_A_RESPONSIBLE)
        self.assertTrue(result.driver_a_responsible)
        self.assertFalse(result.driver_b_responsible)
        self.assertEqual(result.driver_a_penalty.kind, PenaltyKind.TIME_5_SECONDS)
        self.assertIsNone(result.driver_b_penalty)

    def test_shared_responsibility_sanctions_each_driver_individually(self):
        result = adjudicate_collision_v372(
            DriverIncidentEvidenceV372("A", (RuleBreach.FORCED_OPPONENT_OFF_TRACK,), PenaltySeverity.MODERATE),
            DriverIncidentEvidenceV372("B", (RuleBreach.MOVED_UNDER_BRAKING_AGAINST_COMMITTED_ATTACKER,), PenaltySeverity.SERIOUS),
        )
        self.assertEqual(result.outcome, CollisionOutcome.SHARED_RESPONSIBILITY)
        self.assertEqual(result.driver_a_penalty.time_seconds, 5)
        self.assertEqual(result.driver_b_penalty.time_seconds, 10)

    def test_no_causal_breach_is_racing_incident(self):
        result = adjudicate_collision_v372(
            DriverIncidentEvidenceV372("A", ()),
            DriverIncidentEvidenceV372("B", ()),
        )
        self.assertEqual(result.outcome, CollisionOutcome.RACING_INCIDENT)
        self.assertIsNone(result.driver_a_penalty)
        self.assertIsNone(result.driver_b_penalty)

    def test_retirement_caused_requires_aggravation_review(self):
        result = adjudicate_collision_v372(
            DriverIncidentEvidenceV372("A", (RuleBreach.FAILED_TO_LEAVE_RACING_SPACE,), PenaltySeverity.SERIOUS, True),
            DriverIncidentEvidenceV372("B", ()),
        )
        self.assertTrue(result.retirement_aggravation_review_required)

    def test_collision_decisions_are_not_appealable(self):
        result = adjudicate_collision_v372(
            DriverIncidentEvidenceV372("A", ()),
            DriverIncidentEvidenceV372("B", ()),
        )
        self.assertFalse(result.appeal_allowed)
        self.assertTrue(decision_is_final_v372())

    def test_responsible_driver_requires_individual_severity(self):
        with self.assertRaisesRegex(ValueError, "severity"):
            adjudicate_collision_v372(
                DriverIncidentEvidenceV372("A", (RuleBreach.UNSAFE_REJOIN,)),
                DriverIncidentEvidenceV372("B", ()),
            )

    def test_off_track_overtake_must_be_returned_within_two_laps(self):
        self.assertFalse(off_track_overtake_penalty_due_v372(
            OffTrackOvertakeStateV372(10, 12), current_lap=12
        ))
        self.assertTrue(off_track_overtake_penalty_due_v372(
            OffTrackOvertakeStateV372(10, None), current_lap=13
        ))
        self.assertTrue(off_track_overtake_penalty_due_v372(
            OffTrackOvertakeStateV372(10, 13), current_lap=13
        ))

    def test_investigation_deadline_is_zero_one_or_two_laps(self):
        self.assertEqual(investigation_deadline_laps_v372(complexity=InvestigationComplexity.OBVIOUS), 0)
        self.assertEqual(investigation_deadline_laps_v372(complexity=InvestigationComplexity.STANDARD), 1)
        self.assertEqual(investigation_deadline_laps_v372(complexity=InvestigationComplexity.COMPLEX), 2)

    def test_one_defensive_move_and_safe_return_are_allowed(self):
        self.assertFalse(defensive_move_is_illegal_v372(
            defensive_direction_changes=1, unsafe_return_to_racing_line=False
        ))
        self.assertTrue(defensive_move_is_illegal_v372(
            defensive_direction_changes=2, unsafe_return_to_racing_line=False
        ))
        self.assertTrue(defensive_move_is_illegal_v372(
            defensive_direction_changes=1, unsafe_return_to_racing_line=True
        ))

    def test_inside_attacker_gets_space_but_not_automatic_position(self):
        result = corner_space_duty_v372(
            inside_attacker_significantly_engaged_before_apex=True
        )
        self.assertTrue(result.space_must_be_left)
        self.assertFalse(result.position_must_be_conceded)
        self.assertTrue(result.both_cars_may_continue_side_by_side)


if __name__ == "__main__":
    unittest.main(verbosity=2)
