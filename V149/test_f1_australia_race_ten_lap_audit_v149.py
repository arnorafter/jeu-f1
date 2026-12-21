import json
import unittest

from V149.f1_australia_race_ten_lap_audit_v149 import (
    build_australia_race_ten_lap_audit_v149,
)


class AustraliaRaceTenLapAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_australia_race_ten_lap_audit_v149()

    def test_archive_and_six_requested_drivers_are_present(self):
        self.assertEqual(self.report["session_name"], "Race")
        self.assertEqual(self.report["source_lap_observation_count"], 998)
        self.assertEqual(
            [x["driver_number"] for x in self.report["drivers"]],
            [1, 55, 11, 16, 4, 81],
        )

    def test_every_available_sample_is_ten_real_consecutive_laps(self):
        for row in self.report["drivers"]:
            if row["available"]:
                self.assertEqual(len(row["lap_numbers"]), 10)
                self.assertTrue(row["consecutive_laps"])
                self.assertTrue(row["same_stint"])
                self.assertEqual(len(row["lap_times_s"]), 10)
                self.assertEqual(set(row["mean_sector_s"]), {"sector_1", "sector_2", "sector_3"})
                self.assertAlmostEqual(
                    sum(row["mean_sector_s"].values()), row["mean_lap_s"], delta=0.15
                )
        print("V149_AUSTRALIA_AUDIT=" + json.dumps(self.report, ensure_ascii=False))

    def test_no_lap_synthesis(self):
        for row in self.report["drivers"]:
            if row["available"]:
                self.assertEqual(len(set(row["lap_numbers"])), 10)


if __name__ == "__main__":
    unittest.main()
