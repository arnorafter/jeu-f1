import unittest

from incident_safety_car_rules_v372 import PenaltyKind, PenaltyDecisionV372
from incident_operations_v372 import (
    MechanicalDisposition,
    StewardDecisionRecordV372,
    append_steward_decision_history_v372,
    disqualification_required_v372,
    format_decision_banner_v372,
    format_warning_banner_v372,
    mechanical_failure_disposition_v372,
    penalty_deadline_expired_v372,
    repair_may_be_attempted_v372,
)


class V372MechanicalTests(unittest.TestCase):
    def test_mobile_failure_can_attempt_to_reach_pits(self):
        self.assertEqual(
            mechanical_failure_disposition_v372(
                can_reach_pits_safely=True, repair_possible_at_pits=True
            ),
            MechanicalDisposition.CONTINUE_TO_PITS,
        )

    def test_unable_to_reach_pits_means_safe_retirement(self):
        self.assertEqual(
            mechanical_failure_disposition_v372(
                can_reach_pits_safely=False, repair_possible_at_pits=True
            ),
            MechanicalDisposition.RETIRE_IN_SAFE_LOCATION,
        )

    def test_no_repair_possible_means_retirement_even_if_car_can_reach_pits(self):
        self.assertEqual(
            mechanical_failure_disposition_v372(
                can_reach_pits_safely=True, repair_possible_at_pits=False
            ),
            MechanicalDisposition.RETIRE_IN_SAFE_LOCATION,
        )

    def test_repairs_are_allowed_only_at_pits(self):
        self.assertTrue(repair_may_be_attempted_v372(at_pits=True, repair_possible=True))
        self.assertFalse(repair_may_be_attempted_v372(at_pits=False, repair_possible=True))
        self.assertFalse(repair_may_be_attempted_v372(at_pits=True, repair_possible=False))


class V372RaceControlNoticeTests(unittest.TestCase):
    def setUp(self):
        self.record = StewardDecisionRecordV372(
            decision_id="DEC-001",
            lap=12,
            driver_ids=("CAR 04", "CAR 12"),
            decision="CAR 04 RESPONSIBLE",
            reason="CAUSING A COLLISION",
            penalties=(PenaltyDecisionV372(PenaltyKind.TIME_5_SECONDS, 5, False, None),),
        )

    def test_decision_banner_contains_drivers_reason_and_penalty(self):
        banner = format_decision_banner_v372(self.record)
        self.assertIn("CAR 04", banner)
        self.assertIn("CAUSING A COLLISION", banner)
        self.assertIn("TIME_5_SECONDS", banner)

    def test_warning_banner_contains_reason_and_count(self):
        banner = format_warning_banner_v372(
            driver_id="CAR 04", reason="DEFENSIVE ZIGZAG", warning_count=2
        )
        self.assertIn("CAR 04", banner)
        self.assertIn("DEFENSIVE ZIGZAG", banner)
        self.assertIn("2", banner)

    def test_history_is_append_only(self):
        history = append_steward_decision_history_v372((), self.record)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0], self.record)

    def test_history_rejects_replacing_an_existing_decision_id(self):
        history = append_steward_decision_history_v372((), self.record)
        with self.assertRaisesRegex(ValueError, "append-only"):
            append_steward_decision_history_v372(history, self.record)


class V372PenaltyDeadlineTests(unittest.TestCase):
    def test_deadline_expires_only_when_no_green_laps_remain_and_not_served(self):
        self.assertTrue(penalty_deadline_expired_v372(
            remaining_green_laps=0, penalty_served=False
        ))
        self.assertFalse(penalty_deadline_expired_v372(
            remaining_green_laps=1, penalty_served=False
        ))
        self.assertFalse(penalty_deadline_expired_v372(
            remaining_green_laps=0, penalty_served=True
        ))

    def test_expired_drive_through_or_stop_go_means_disqualification(self):
        self.assertTrue(disqualification_required_v372(
            is_drive_through_or_stop_go=True,
            remaining_green_laps=0,
            penalty_served=False,
        ))

    def test_safety_car_or_red_flag_suspends_disqualification(self):
        self.assertFalse(disqualification_required_v372(
            is_drive_through_or_stop_go=True,
            remaining_green_laps=0,
            penalty_served=False,
            safety_car_active=True,
        ))
        self.assertFalse(disqualification_required_v372(
            is_drive_through_or_stop_go=True,
            remaining_green_laps=0,
            penalty_served=False,
            red_flag_active=True,
        ))

    def test_time_penalty_is_not_drive_through_disqualification(self):
        self.assertFalse(disqualification_required_v372(
            is_drive_through_or_stop_go=False,
            remaining_green_laps=0,
            penalty_served=False,
        ))


if __name__ == "__main__":
    unittest.main(verbosity=2)
