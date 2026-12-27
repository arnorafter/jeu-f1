import unittest

from V286.qualifying_attempt_ledger_v286 import build_qualifying_timing_table_v286


ROSTER = [f"driver-{index:02d}" for index in range(1, 19)]


def attempt(attempt_id, driver_id, lap, sectors):
    return {"attempt_id": attempt_id, "driver_id": driver_id,
            "lap_time_s": lap, "sector_times_s": sectors}


class V286QualifyingAttemptLedgerTests(unittest.TestCase):
    def test_best_observed_lap_is_selected_for_all_18_drivers(self):
        attempts = [
            attempt(f"{driver}-slow", driver, 80.0 + index / 100,
                    [20.0, 40.0, 20.0 + index / 100])
            for index, driver in enumerate(ROSTER)
        ]
        attempts += [attempt("driver-01-fast", ROSTER[0], 79.5, [19.8, 39.8, 19.9])]
        result = build_qualifying_timing_table_v286("Q1", ROSTER, attempts)
        self.assertEqual(result["classified_driver_count"], 18)
        self.assertEqual(result["unclassified_driver_count"], 0)
        self.assertEqual(result["drivers"][0]["driver_id"], ROSTER[0])
        self.assertEqual(result["drivers"][0]["attempt_id"], "driver-01-fast")
        self.assertEqual(result["drivers"][0]["position"], 1)

    def test_missing_attempts_remain_unclassified_not_synthesized(self):
        result = build_qualifying_timing_table_v286(
            "Q2", ROSTER, [attempt("only", ROSTER[3], 80.0, [20, 40, 20])]
        )
        self.assertEqual(result["classified_driver_count"], 1)
        self.assertEqual(result["unclassified_driver_count"], 17)
        missing = [row for row in result["drivers"] if row["lap_time_s"] is None]
        self.assertEqual(len(missing), 17)
        self.assertTrue(all(row["position"] is None for row in missing))
        self.assertFalse(result["missing_attempts_invented"])
        self.assertFalse(result["elimination_rules_applied"])

    def test_equal_times_have_stable_display_order_without_sporting_claim(self):
        attempts = [
            attempt("b", ROSTER[1], 80.0, [20, 40, 20]),
            attempt("a", ROSTER[0], 80.0, [20, 40, 20]),
        ]
        result = build_qualifying_timing_table_v286("Q2", ROSTER, attempts)
        self.assertEqual([row["driver_id"] for row in result["drivers"][:2]],
                         sorted(ROSTER[:2]))
        self.assertIn("no sporting tie-break", result["equal_time_display_order"])

    def test_rejects_duplicate_roster_unknown_driver_and_duplicate_attempt(self):
        with self.assertRaisesRegex(ValueError, "unique"):
            build_qualifying_timing_table_v286("Q1", ROSTER[:-1] + [ROSTER[0]], [])
        with self.assertRaisesRegex(ValueError, "unknown driver"):
            build_qualifying_timing_table_v286(
                "Q1", ROSTER, [attempt("x", "unknown", 80, [20, 40, 20])]
            )
        with self.assertRaisesRegex(ValueError, "duplicate attempt_id"):
            build_qualifying_timing_table_v286(
                "Q1", ROSTER, [
                    attempt("x", ROSTER[0], 80, [20, 40, 20]),
                    attempt("x", ROSTER[1], 81, [20, 40, 21]),
                ]
            )

    def test_rejects_invalid_or_non_reconciling_sector_times(self):
        for bad in (
            attempt("short", ROSTER[0], 80, [20, 40]),
            attempt("zero", ROSTER[0], 80, [20, 60, 0]),
            attempt("nan", ROSTER[0], 80, [20, float("nan"), 20]),
            attempt("mismatch", ROSTER[0], 80, [20, 40, 21]),
        ):
            with self.subTest(attempt=bad["attempt_id"]):
                with self.assertRaises(ValueError):
                    build_qualifying_timing_table_v286("Q1", ROSTER, [bad])

    def test_only_q1_q2_are_accepted(self):
        for session in ("QX", "EL1", "EL2", "EL3", "RACE", "Q4"):
            with self.subTest(session=session), self.assertRaises(ValueError):
                build_qualifying_timing_table_v286(session, ROSTER, [])


if __name__ == "__main__":
    unittest.main()
