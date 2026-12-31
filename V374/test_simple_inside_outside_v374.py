import unittest

from simple_inside_outside_v374 import (
    DuelSideEvidenceV374,
    TrackSideV374,
    TurnDirectionV374,
    classify_duel_sides_v374,
)


class SimpleInsideOutsideV374Tests(unittest.TestCase):
    def test_right_turn_inside_attacker_requires_space(self):
        result = classify_duel_sides_v374(DuelSideEvidenceV374(
            2.0, -2.0, TurnDirectionV374.RIGHT, True,
        ))
        self.assertEqual(result.attacker_side, TrackSideV374.INSIDE)
        self.assertEqual(result.defender_side, TrackSideV374.OUTSIDE)
        self.assertTrue(result.outside_driver_must_leave_space)
        self.assertFalse(result.outside_driver_must_concede_position)
        self.assertTrue(result.both_drivers_may_continue_side_by_side)

    def test_left_turn_inside_attacker_requires_space(self):
        result = classify_duel_sides_v374(DuelSideEvidenceV374(
            -2.0, 2.0, TurnDirectionV374.LEFT, True,
        ))
        self.assertTrue(result.outside_driver_must_leave_space)

    def test_outside_attacker_does_not_trigger_inside_rule(self):
        result = classify_duel_sides_v374(DuelSideEvidenceV374(
            -2.0, 2.0, TurnDirectionV374.RIGHT, True,
        ))
        self.assertEqual(result.attacker_side, TrackSideV374.OUTSIDE)
        self.assertFalse(result.outside_driver_must_leave_space)

    def test_not_significantly_alongside_does_not_trigger_duty(self):
        result = classify_duel_sides_v374(DuelSideEvidenceV374(
            2.0, -2.0, TurnDirectionV374.RIGHT, False,
        ))
        self.assertFalse(result.outside_driver_must_leave_space)

    def test_centreline_ambiguity_does_not_invent_a_side(self):
        result = classify_duel_sides_v374(DuelSideEvidenceV374(
            0.0, -2.0, TurnDirectionV374.RIGHT, True,
        ))
        self.assertEqual(result.attacker_side, TrackSideV374.UNKNOWN)
        self.assertFalse(result.outside_driver_must_leave_space)

    def test_rejects_non_boolean_overlap_evidence(self):
        with self.assertRaises(TypeError):
            classify_duel_sides_v374(DuelSideEvidenceV374(
                2.0, -2.0, TurnDirectionV374.RIGHT, 1,
            ))


if __name__ == "__main__":
    unittest.main(verbosity=2)
