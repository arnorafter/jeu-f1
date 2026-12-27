import unittest

from V284.qualifying_sector_timing_v284 import (
    SECONDS_PER_POINT,
    build_session_sector_timing_v284,
    distribute_lap_delta_v284,
    qualifying_lap_delta_v284,
)


class V284QualifyingSectorTimingTests(unittest.TestCase):
    def test_24_points_equal_two_tenths_per_lap(self):
        self.assertAlmostEqual(qualifying_lap_delta_v284(60) - qualifying_lap_delta_v284(84), 0.2)
        self.assertAlmostEqual(qualifying_lap_delta_v284(99), -0.2)
        self.assertAlmostEqual(SECONDS_PER_POINT, 0.2 / 24)

    def test_note_90_and_60_create_quarter_second_gap_per_lap(self):
        self.assertAlmostEqual(qualifying_lap_delta_v284(90), -0.125)
        self.assertAlmostEqual(qualifying_lap_delta_v284(60), 0.125)
        self.assertAlmostEqual(
            qualifying_lap_delta_v284(60) - qualifying_lap_delta_v284(90),
            0.25,
        )

    def test_delta_is_distributed_proportionally_across_three_sectors(self):
        result = distribute_lap_delta_v284((20.0, 40.0, 20.0), -0.125)
        self.assertEqual(result["sector_names"], ["S1", "S2", "S3"])
        self.assertEqual(result["sector_deltas_s"], [-0.03125, -0.0625, -0.03125])
        self.assertEqual(result["cumulative_times_s"], [19.96875, 59.90625, 79.875])
        self.assertAlmostEqual(sum(result["sector_times_s"]), 79.875)

    def test_only_q1_and_q2_apply_driver_qualifying_effect(self):
        for session in ("Q1", "Q2"):
            result = build_session_sector_timing_v284(session, (20, 40, 20), 90)
            self.assertTrue(result["qualifying_effect_applied"])
            self.assertAlmostEqual(result["lap_delta_s"], -0.125)
        for session in ("EL1", "EL2", "EL3", "RACE"):
            result = build_session_sector_timing_v284(session, (20, 40, 20), 90)
            self.assertFalse(result["qualifying_effect_applied"])
            self.assertEqual(result["lap_delta_s"], 0.0)

    def test_q1_q2_require_a_note_and_all_sessions_require_three_valid_sectors(self):
        with self.assertRaisesRegex(ValueError, "qualifying note"):
            build_session_sector_timing_v284("Q1", (20, 40, 20))
        for bad in ((20, 40), (20, 0, 20), (20, float("nan"), 20)):
            with self.assertRaises(ValueError):
                distribute_lap_delta_v284(bad, -0.1)

    def test_only_official_session_labels_are_accepted(self):
        for session in ("EL1", "EL2", "EL3", "Q1", "Q2", "RACE"):
            with self.subTest(session=session):
                result = build_session_sector_timing_v284(
                    session, (20.0, 40.0, 20.0), 90 if session in ("Q1", "Q2") else None
                )
                self.assertEqual(result["session"], session)
        for session in ("OTHER", "FP1"):
            with self.subTest(session=session), self.assertRaises(ValueError):
                build_session_sector_timing_v284(session, (20.0, 40.0, 20.0), 90)

    def test_invalid_notes_are_rejected(self):
        for bad in (59, 101, 75.0, True):
            with self.assertRaises(ValueError):
                qualifying_lap_delta_v284(bad)


if __name__ == "__main__":
    unittest.main()
