import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V285.session_sector_timing_v285 import (
    build_sector_reference_v285,
    build_session_sector_timing_v285,
    calculate_three_sector_times_v285,
)


class V285ThreeSectorTimingTests(unittest.TestCase):
    def test_all_18_circuits_have_three_positive_sector_shares(self):
        for gp in OFFICIAL_GPS:
            with self.subTest(gp=gp):
                result = build_sector_reference_v285(gp)
                self.assertEqual(result["sector_names"], ["S1", "S2", "S3"])
                self.assertEqual(len(result["sector_shares"]), 3)
                self.assertTrue(all(value > 0 for value in result["sector_shares"]))
                self.assertAlmostEqual(sum(result["sector_shares"]), 1.0, places=10)
                self.assertGreater(result["total_distance_m"], 0)

    def test_sector_times_and_cumulative_splits_reconcile_to_lap(self):
        result = calculate_three_sector_times_v285("Australia", 80.0)
        self.assertEqual(len(result["sector_times_s"]), 3)
        self.assertAlmostEqual(sum(result["sector_times_s"]), 80.0, places=8)
        self.assertAlmostEqual(result["cumulative_times_s"][-1], 80.0, places=8)
        self.assertAlmostEqual(result["cumulative_times_s"][0], result["sector_times_s"][0])
        self.assertAlmostEqual(
            result["cumulative_times_s"][1],
            result["sector_times_s"][0] + result["sector_times_s"][1],
        )

    def test_qualifying_gain_is_allocated_in_sector_time_proportion(self):
        result = build_session_sector_timing_v285("Australia", "Q1", 80.0, 90)
        self.assertTrue(result["qualifying_effect_applied"])
        self.assertAlmostEqual(result["lap_delta_s"], -0.125)
        for share, delta in zip(result["sector_shares"], result["sector_deltas_s"]):
            self.assertAlmostEqual(delta, -0.125 * share, places=8)
        self.assertAlmostEqual(result["lap_time_s"], 79.875, places=8)

    def test_qualifying_effect_applies_only_to_q1_and_q2(self):
        for session in ("Q1", "Q2"):
            result = build_session_sector_timing_v285("Monza", session, 80.0, 90)
            self.assertTrue(result["qualifying_effect_applied"])
            self.assertAlmostEqual(result["lap_time_s"], 79.875, places=8)
        for session in ("EL1", "EL2", "EL3", "RACE"):
            result = build_session_sector_timing_v285("Monza", session, 80.0, 90)
            self.assertFalse(result["qualifying_effect_applied"])
            self.assertEqual(result["lap_delta_s"], 0.0)
            self.assertAlmostEqual(result["lap_time_s"], 80.0, places=8)

    def test_only_official_session_labels_are_accepted(self):
        for session in ("EL1", "EL2", "EL3", "Q1", "Q2", "RACE"):
            with self.subTest(session=session):
                result = build_session_sector_timing_v285(
                    "Monza", session, 80.0, 90 if session in ("Q1", "Q2") else None
                )
                self.assertEqual(result["session"], session)
        for session in ("OTHER", "FP1"):
            with self.subTest(session=session), self.assertRaises(ValueError):
                build_session_sector_timing_v285("Monza", session, 80.0, 90)

    def test_q1_q2_require_a_valid_driver_note(self):
        with self.assertRaisesRegex(ValueError, "qualifying note"):
            build_session_sector_timing_v285("Monza", "Q1", 80.0)
        with self.assertRaises(ValueError):
            build_session_sector_timing_v285("Monza", "Q2", 80.0, 101)


if __name__ == "__main__":
    unittest.main()
