import unittest

from corner_space_contract_v371 import (
    CornerEngagementEvidenceV371,
    CornerSpaceStatusV371,
    decide_corner_space_duty_v371,
)


class V371CornerSpaceContractTests(unittest.TestCase):
    def test_significant_inside_engagement_requires_space_not_concession(self):
        result = decide_corner_space_duty_v371(
            CornerEngagementEvidenceV371(True)
        )
        self.assertEqual(result.status, CornerSpaceStatusV371.SPACE_REQUIRED)
        self.assertTrue(result.outside_driver_must_leave_space)
        self.assertFalse(result.outside_driver_must_concede_position)
        self.assertTrue(result.both_drivers_may_continue_side_by_side)

    def test_no_significant_engagement_does_not_create_special_duty(self):
        result = decide_corner_space_duty_v371(
            CornerEngagementEvidenceV371(False)
        )
        self.assertEqual(
            result.status,
            CornerSpaceStatusV371.NO_SPECIAL_SPACE_DUTY_ESTABLISHED,
        )
        self.assertFalse(result.outside_driver_must_leave_space)
        self.assertFalse(result.outside_driver_must_concede_position)
        self.assertFalse(result.both_drivers_may_continue_side_by_side)

    def test_contract_does_not_assign_fault(self):
        for engaged in (True, False):
            with self.subTest(engaged=engaged):
                result = decide_corner_space_duty_v371(
                    CornerEngagementEvidenceV371(engaged)
                )
                self.assertFalse(result.fault_determined)

    def test_rejects_non_contract_input(self):
        with self.assertRaises(TypeError):
            decide_corner_space_duty_v371({"engaged": True})

    def test_rejects_non_boolean_evidence(self):
        with self.assertRaises(TypeError):
            decide_corner_space_duty_v371(
                CornerEngagementEvidenceV371(1)  # type: ignore[arg-type]
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
