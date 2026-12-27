"""V237 tests: evidence gating, context isolation and frozen penalty coefficient."""
import math
import unittest

from V237.setup_optimum_penalty_v237 import (
    PENALTY_SECONDS_PER_POINT,
    calculate_setup_penalty_v237,
    calculate_setup_penalties_v237,
)


def target(**overrides):
    row = {
        "gp": "Monza", "session": "FP1", "parameter": "front_wing",
        "optimal_value": 7, "unit": "game_points",
        "status": "APPROVED", "source": "approved-test-fixture",
        "source_date": "2026-12-26",
    }
    row.update(overrides)
    return row


class SetupOptimumPenaltyV237Tests(unittest.TestCase):
    def test_exact_frozen_coefficient_and_no_target_disclosure(self):
        result = calculate_setup_penalty_v237(
            gp="Monza", session="FP1", parameter="front_wing",
            actual_value=9, approved_target=target(),
        )
        self.assertEqual(PENALTY_SECONDS_PER_POINT, 0.00526316)
        self.assertAlmostEqual(result["penalty_seconds"], 2 * 0.00526316, places=12)
        self.assertFalse(result["target_value_disclosed"])
        self.assertNotIn("optimal_value", result)

    def test_context_isolated_by_gp_session_and_parameter(self):
        for field, value in (("gp", "Spa"), ("session", "FP2"), ("parameter", "rear_wing")):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "does not match"):
                calculate_setup_penalty_v237(
                    gp="Monza", session="FP1", parameter="front_wing",
                    actual_value=7, approved_target=target(**{field: value}),
                )

    def test_unapproved_or_provisional_target_is_rejected(self):
        for status in ("PROVISIONAL", "DIAGNOSTIC_ONLY", "REJECTED"):
            with self.subTest(status=status), self.assertRaisesRegex(ValueError, "not approved"):
                calculate_setup_penalty_v237(
                    gp="Monza", session="FP1", parameter="front_wing",
                    actual_value=7, approved_target=target(status=status),
                )

    def test_missing_or_untraceable_evidence_is_rejected(self):
        row = target()
        del row["source"]
        with self.assertRaisesRegex(ValueError, "missing fields"):
            calculate_setup_penalty_v237(
                gp="Monza", session="FP1", parameter="front_wing",
                actual_value=7, approved_target=row,
            )

    def test_non_finite_and_boolean_values_are_rejected(self):
        for value in (True, float("nan"), float("inf")):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "finite number"):
                calculate_setup_penalty_v237(
                    gp="Monza", session="FP1", parameter="front_wing",
                    actual_value=value, approved_target=target(),
                )

    def test_batch_requires_target_for_every_setting_and_no_duplicates(self):
        with self.assertRaisesRegex(ValueError, "no approved target"):
            calculate_setup_penalties_v237(
                gp="Monza", session="FP1", actual_settings={"rear_wing": 5},
                approved_targets=[target()],
            )
        with self.assertRaisesRegex(ValueError, "duplicate"):
            calculate_setup_penalties_v237(
                gp="Monza", session="FP1", actual_settings={"front_wing": 8},
                approved_targets=[target(), target()],
            )

    def test_batch_sums_only_approved_context_matched_rows(self):
        second = target(parameter="rear_wing", optimal_value=4)
        result = calculate_setup_penalties_v237(
            gp="Monza", session="FP1",
            actual_settings={"front_wing": 9, "rear_wing": 5},
            approved_targets=[target(), second],
        )
        self.assertEqual(result["parameter_count"], 2)
        self.assertAlmostEqual(result["total_penalty_seconds"], 3 * 0.00526316, places=12)
        self.assertFalse(result["target_values_disclosed"])

    def test_zero_deviation_has_zero_penalty(self):
        result = calculate_setup_penalty_v237(
            gp="Monza", session="FP1", parameter="front_wing",
            actual_value=7, approved_target=target(),
        )
        self.assertEqual(result["penalty_seconds"], 0.0)


if __name__ == "__main__":
    unittest.main()
