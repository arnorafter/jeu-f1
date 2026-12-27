import unittest

from V289.qualifying_grid_v289 import build_qualifying_grid_v289


ROSTER = [
    {"driver": f"driver-{index:02d}", "team": f"team-{(index - 1) // 3 + 1}"}
    for index in range(1, 19)
]


def observed_attempt(attempt_id, driver_id, lap_time):
    return {
        "attempt_id": attempt_id,
        "driver_id": driver_id,
        "lap_time_s": lap_time,
        "sector_times_s": [20.0, 40.0, lap_time - 60.0],
    }


def complete_q1():
    return [
        observed_attempt(f"q1-{index:02d}", row["driver"], 80.0 + index / 10)
        for index, row in enumerate(ROSTER)
    ]


def complete_q2():
    return [
        observed_attempt(f"q2-{index:02d}", ROSTER[index]["driver"], 78.0 + index / 100)
        for index in range(9)
    ]


class QualifyingGridV289Tests(unittest.TestCase):
    def test_builds_full_18_car_grid_from_q1_18_to_9_and_q2_9(self):
        result = build_qualifying_grid_v289(ROSTER, complete_q1(), complete_q2())
        self.assertEqual(result["version"], "V289")
        self.assertEqual(result["q1_driver_count"], 18)
        self.assertEqual(result["q1_qualified_count"], 9)
        self.assertEqual(result["q2_driver_count"], 9)
        self.assertEqual(result["grid_driver_count"], 18)
        self.assertEqual([row["position"] for row in result["grid"]], list(range(1, 19)))
        self.assertTrue(all(row["source_session"] == "Q2" for row in result["grid"][:9]))
        self.assertTrue(all(row["source_session"] == "Q1" for row in result["grid"][9:]))
        self.assertEqual(
            {row["driver"] for row in result["grid"][:9]},
            {row["driver"] for row in complete_q1()[:9]},
        )
        self.assertFalse(result["q3_present"])
        self.assertFalse(result["synthetic_times_generated"])

    def test_rejects_missing_q1_lap_for_any_official_driver(self):
        with self.assertRaisesRegex(ValueError, "Q1 requires"):
            build_qualifying_grid_v289(ROSTER, complete_q1()[:-1], complete_q2())

    def test_rejects_missing_q2_lap_for_a_qualifier(self):
        with self.assertRaisesRegex(ValueError, "Q2 requires"):
            build_qualifying_grid_v289(ROSTER, complete_q1(), complete_q2()[:-1])

    def test_rejects_q2_attempt_from_a_driver_not_qualified_in_q1(self):
        q2 = complete_q2()
        q2[-1] = observed_attempt("q2-outside", ROSTER[9]["driver"], 78.08)
        with self.assertRaisesRegex(ValueError, "Q2 requires"):
            build_qualifying_grid_v289(ROSTER, complete_q1(), q2)

    def test_rejects_more_than_two_attempts_per_driver_and_session(self):
        q1 = complete_q1()
        q1.extend([
            observed_attempt("q1-extra-1", ROSTER[0]["driver"], 79.9),
            observed_attempt("q1-extra-2", ROSTER[0]["driver"], 79.8),
        ])
        with self.assertRaisesRegex(ValueError, "at most two"):
            build_qualifying_grid_v289(ROSTER, q1, complete_q2())

    def test_rejects_tie_at_q1_cutoff_and_any_unresolved_q2_tie(self):
        q1 = complete_q1()
        q1[8] = observed_attempt("q1-cutoff-tie", ROSTER[8]["driver"], 80.9)
        with self.assertRaisesRegex(ValueError, "equal best lap times"):
            build_qualifying_grid_v289(ROSTER, q1, complete_q2())
        q2 = complete_q2()
        q2[1] = observed_attempt("q2-tie", ROSTER[1]["driver"], 78.0)
        with self.assertRaisesRegex(ValueError, "equal best lap times"):
            build_qualifying_grid_v289(ROSTER, complete_q1(), q2)

    def test_rejects_non_string_or_unhashable_driver_identifiers(self):
        q1 = complete_q1()
        q1[0] = observed_attempt("q1-invalid-driver", ["driver-01"], 80.0)
        with self.assertRaisesRegex(ValueError, "unknown driver"):
            build_qualifying_grid_v289(ROSTER, q1, complete_q2())

    def test_rejects_duplicate_roster_names(self):
        roster = list(ROSTER)
        roster[-1] = dict(roster[0])
        with self.assertRaisesRegex(ValueError, "unique"):
            build_qualifying_grid_v289(roster, complete_q1(), complete_q2())


if __name__ == "__main__":
    unittest.main()
