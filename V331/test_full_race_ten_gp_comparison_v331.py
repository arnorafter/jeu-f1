import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V117.fixtures_v117 import synthetic_complete_input
from V331.full_race_ten_gp_comparison_v331 import (
    DEFAULT_TEN_GPS, run_full_race_ten_gp_comparison_v331,
)


class FullRaceTenGpComparisonV331Tests(unittest.TestCase):
    def test_runs_paired_full_races_for_18_drivers_over_ten_gps(self):
        payload = synthetic_complete_input()
        payload["_test_fixture_synthetic"] = True
        report = run_full_race_ten_gp_comparison_v331(payload)
        self.assertEqual(report["comparison_type"], "paired_full_race_engine_simulation")
        self.assertEqual(report["gp_count"], 10)
        self.assertEqual(report["gps"], list(OFFICIAL_GPS[:10]))
        self.assertEqual(report["driver_count"], 18)
        self.assertEqual(report["race_count"], 20)
        self.assertEqual(report["driver_gp_row_count"], 180)
        self.assertEqual(len(report["grand_prix_reports"]), 10)
        self.assertEqual(len(report["baseline_championship"]), 18)
        self.assertEqual(len(report["calibrated_championship"]), 18)
        self.assertTrue(all(row["race_starts"] == 10 for row in report["baseline_championship"]))
        self.assertTrue(all(row["race_starts"] == 10 for row in report["calibrated_championship"]))
        self.assertTrue(report["synthetic_inputs"])
        for gp in report["grand_prix_reports"]:
            self.assertEqual(gp["driver_count"], 18)
            self.assertEqual(len(gp["baseline_classification"]), 18)
            self.assertEqual(len(gp["calibrated_classification"]), 18)
            self.assertEqual(gp["driver_chronometry_report"]["calibration_version"], "V318")

    def test_rejects_wrong_gp_count_duplicates_and_non_official_gp(self):
        payload = synthetic_complete_input()
        with self.assertRaisesRegex(ValueError, "exactly ten"):
            run_full_race_ten_gp_comparison_v331(payload, OFFICIAL_GPS[:9])
        with self.assertRaisesRegex(ValueError, "exactly ten"):
            run_full_race_ten_gp_comparison_v331(payload, (OFFICIAL_GPS[0],) * 10)
        with self.assertRaisesRegex(ValueError, "non-official"):
            run_full_race_ten_gp_comparison_v331(payload, ("Not a GP",) + OFFICIAL_GPS[1:10])

    def test_rejects_incomplete_season_payload_instead_of_inventing_inputs(self):
        payload = synthetic_complete_input()
        payload["rounds"] = payload["rounds"][:9]
        with self.assertRaisesRegex(ValueError, "18 explicit Grand Prix"):
            run_full_race_ten_gp_comparison_v331(payload)


if __name__ == "__main__":
    unittest.main()
