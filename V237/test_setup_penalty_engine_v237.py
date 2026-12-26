import unittest

from V237.setup_penalty_engine_v237 import (
    PARAMETER_ORDER,
    calculate_setup_penalty_v237,
)

BASE = {
    "front_wing": 50,
    "rear_wing": 55,
    "ride_height": 50,
    "engine_race_mode": 70,
    "engine_qualifying_mode": 80,
    "suspension": 45,
    "brake_balance": 55,
    "differential": 40,
}


class SetupPenaltyV237Tests(unittest.TestCase):
    def test_exact_match_has_no_penalty(self):
        result = calculate_setup_penalty_v237(BASE, BASE, "RACE")
        self.assertEqual(result["total_penalty_seconds_per_lap"], 0.0)
        self.assertEqual(result["total_deviation_points_internal"], 0)

    def test_five_point_gap_uses_approved_coefficient(self):
        chosen = dict(BASE)
        chosen["front_wing"] += 5
        result = calculate_setup_penalty_v237(chosen, BASE, "QUALIFYING")
        self.assertAlmostEqual(result["total_penalty_seconds_per_lap"], 0.0263158, places=10)

    def test_285_total_gap_matches_calibration_scenario(self):
        targets = {key: 0 for key in PARAMETER_ORDER}
        chosen = dict(zip(PARAMETER_ORDER, (36, 36, 36, 36, 36, 35, 35, 35)))
        result = calculate_setup_penalty_v237(chosen, targets, "RACE")
        self.assertEqual(result["total_deviation_points_internal"], 285)
        self.assertAlmostEqual(result["total_penalty_seconds_per_lap"], 1.5000006, places=10)

    def test_absolute_gap_is_direction_independent(self):
        higher = dict(BASE)
        lower = dict(BASE)
        higher["rear_wing"] += 7
        lower["rear_wing"] -= 7
        a = calculate_setup_penalty_v237(higher, BASE, "RACE")
        b = calculate_setup_penalty_v237(lower, BASE, "RACE")
        self.assertEqual(a["total_penalty_seconds_per_lap"], b["total_penalty_seconds_per_lap"])

    def test_session_is_explicit_and_validated(self):
        for session in ("QUALIFYING", "RACE"):
            self.assertEqual(calculate_setup_penalty_v237(BASE, BASE, session)["session"], session)
        with self.assertRaises(ValueError):
            calculate_setup_penalty_v237(BASE, BASE, "PRACTICE")

    def test_requires_exactly_eight_integer_values_in_range(self):
        for bad in ({}, {**BASE, "unknown": 1}, {**BASE, "front_wing": True},
                    {**BASE, "front_wing": 101}, {**BASE, "front_wing": 2.5}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                calculate_setup_penalty_v237(bad, BASE, "RACE")
        with self.assertRaises(ValueError):
            calculate_setup_penalty_v237(BASE, {**BASE, "differential": -1}, "RACE")

    def test_result_never_returns_targets_or_parameter_gaps(self):
        result = calculate_setup_penalty_v237(BASE, BASE, "RACE")
        self.assertNotIn("hidden_optima", result)
        self.assertNotIn("optimal_values", result)
        self.assertNotIn("parameter_breakdown", result)
        self.assertFalse(result["hidden_optima_exposed"])
        self.assertFalse(result["parameter_breakdown_exposed"])


if __name__ == "__main__":
    unittest.main()
