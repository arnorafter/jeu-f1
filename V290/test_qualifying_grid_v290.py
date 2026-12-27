import unittest

from V290.qualifying_grid_v290 import (
    build_qualifying_grid_v290, build_qualifying_session_table_v290,
)

ROSTER = [
    {"driver": f"driver-{i:02d}", "team": f"team-{(i - 1) // 3 + 1}"}
    for i in range(1, 19)
]


def attempt(session, i, lap, completed):
    return {
        "attempt_id": f"{session}-{i:02d}",
        "driver_id": ROSTER[i - 1]["driver"],
        "lap_time_s": lap,
        "sector_times_s": [20.0, 40.0, lap - 60.0],
        "completed_at_s": completed,
    }


def q1_times():
    return [attempt("Q1", i, 80.0 + i / 10, 100.0 + i) for i in range(1, 19)]


def q2_times(qualifiers):
    return [
        {
            "attempt_id": f"Q2-{index:02d}",
            "driver_id": driver,
            "lap_time_s": 78.0 + index / 100,
            "sector_times_s": [20.0, 40.0, 18.0 + index / 100],
            "completed_at_s": 200.0 + index,
        }
        for index, driver in enumerate(qualifiers, start=1)
    ]


class QualifyingGridV290Tests(unittest.TestCase):
    def test_equal_q1_cutoff_time_goes_to_earlier_completed_lap(self):
        q1 = q1_times()
        q1[8] = attempt("Q1", 9, 80.9, 150.0)
        q1[9] = attempt("Q1", 10, 80.9, 120.0)
        q1_ranked = build_qualifying_session_table_v290("Q1", ROSTER, q1)["drivers"]
        self.assertEqual(q1_ranked[8]["driver_id"], ROSTER[9]["driver"])
        self.assertEqual(q1_ranked[9]["driver_id"], ROSTER[8]["driver"])
        qualifiers = [row["driver_id"] for row in q1_ranked[:9]]
        result = build_qualifying_grid_v290(ROSTER, q1, q2_times(qualifiers))
        self.assertEqual(result["grid"][8]["driver"], ROSTER[9]["driver"])
        self.assertEqual(result["grid"][9]["driver"], ROSTER[8]["driver"])
        self.assertEqual(result["tie_policy"], "earliest_completed_equal_lap_first")

    def test_equal_q2_time_goes_to_earlier_completed_lap(self):
        q1 = q1_times()
        qualifiers = [row["driver_id"] for row in sorted(q1, key=lambda row: row["lap_time_s"])[:9]]
        q2 = q2_times(qualifiers)
        q2[0]["lap_time_s"] = 78.0
        q2[1]["lap_time_s"] = 78.0
        q2[0]["sector_times_s"] = [20.0, 40.0, 18.0]
        q2[1]["sector_times_s"] = [20.0, 40.0, 18.0]
        q2[0]["completed_at_s"] = 250.0
        q2[1]["completed_at_s"] = 230.0
        result = build_qualifying_grid_v290(ROSTER, q1, q2)
        self.assertEqual(result["grid"][0]["driver"], q2[1]["driver_id"])
        self.assertEqual(result["grid"][1]["driver"], q2[0]["driver_id"])

    def test_equal_best_attempts_for_same_driver_keep_earlier_one(self):
        q1 = q1_times()
        q1[0] = {**attempt("Q1", 1, 79.0, 180.0), "attempt_id": "Q1-driver-1-later"}
        q1.append({**attempt("Q1", 1, 79.0, 160.0), "attempt_id": "Q1-driver-1-earlier"})
        result = build_qualifying_session_table_v290("Q1", ROSTER, q1)
        first = next(row for row in result["drivers"] if row["driver_id"] == ROSTER[0]["driver"])
        self.assertEqual(first["attempt_id"], "Q1-driver-1-earlier")
        self.assertEqual(first["completed_at_s"], 160.0)

    def test_same_driver_equal_best_attempts_with_identical_timestamp_are_rejected(self):
        for attempts in (("later", "earlier"), ("earlier", "later")):
            q1 = q1_times()
            first = attempt("Q1", 1, 79.0, 160.0)
            second = attempt("Q1", 1, 79.0, 160.0)
            first["attempt_id"] = f"Q1-driver-1-{attempts[0]}"
            second["attempt_id"] = f"Q1-driver-1-{attempts[1]}"
            q1[0] = first
            q1.append(second)
            with self.assertRaisesRegex(ValueError, "completion timestamps are identical"):
                build_qualifying_session_table_v290("Q1", ROSTER, q1)

    def test_missing_timestamp_and_ambiguous_equal_timestamp_are_rejected(self):
        q1 = q1_times()
        q1[1]["lap_time_s"] = q1[0]["lap_time_s"]
        q1[1]["sector_times_s"] = list(q1[0]["sector_times_s"])
        del q1[0]["completed_at_s"]
        with self.assertRaisesRegex(ValueError, "require completed_at_s"):
            build_qualifying_session_table_v290("Q1", ROSTER, q1)
        q1 = q1_times()
        q1[0]["lap_time_s"] = 80.2
        q1[1]["lap_time_s"] = 80.2
        q1[0]["sector_times_s"] = [20.0, 40.0, 20.2]
        q1[1]["sector_times_s"] = [20.0, 40.0, 20.2]
        q1[0]["completed_at_s"] = 99.0
        q1[1]["completed_at_s"] = 99.0
        with self.assertRaisesRegex(ValueError, "timestamps are identical"):
            build_qualifying_session_table_v290("Q1", ROSTER, q1)

    def test_q2_requires_exactly_the_nine_q1_qualifiers(self):
        q1 = q1_times()
        qualifiers = [row["driver_id"] for row in sorted(q1, key=lambda row: row["lap_time_s"])[:9]]
        q2 = q2_times(qualifiers)
        q2[0]["driver_id"] = ROSTER[9]["driver"]
        with self.assertRaisesRegex(ValueError, "outside the required"):
            build_qualifying_grid_v290(ROSTER, q1, q2)


if __name__ == "__main__":
    unittest.main()
