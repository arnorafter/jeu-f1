import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V271.race_distance_reference_v271 import (
    build_race_distance_reference_v271,
    calculate_explicit_race_distance_km_v271,
)


class RaceDistanceReferenceV271Tests(unittest.TestCase):
    def test_reference_contains_all_18_gps_in_approved_order(self):
        rows = build_race_distance_reference_v271()
        self.assertEqual(tuple(row["gp"] for row in rows), OFFICIAL_GPS)
        self.assertEqual(len(rows), 18)
        self.assertTrue(all(row["lap_length_km"] > 0 for row in rows))

    def test_both_german_circuits_remain_separate(self):
        rows = {row["gp"]: row for row in build_race_distance_reference_v271()}
        self.assertIn("Hockenheim", rows)
        self.assertIn("Nürburgring", rows)
        self.assertNotEqual(rows["Hockenheim"]["lap_length_km"], rows["Nürburgring"]["lap_length_km"])

    def test_reference_does_not_assign_lap_count_or_race_distance(self):
        for row in build_race_distance_reference_v271():
            self.assertIsNone(row["race_laps"])
            self.assertIsNone(row["race_distance_km"])
            self.assertEqual(row["status"], "lap_geometry_available_race_laps_not_assigned")

    def test_total_distance_uses_only_the_explicit_lap_count(self):
        row = next(item for item in build_race_distance_reference_v271() if item["gp"] == "Monza")
        self.assertEqual(
            calculate_explicit_race_distance_km_v271("Monza", 70),
            round(row["lap_length_km"] * 70, 6),
        )

    def test_rejects_missing_invalid_or_boolean_lap_count(self):
        for value in (None, 2, 201, 3.5, True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    calculate_explicit_race_distance_km_v271("Monza", value)

    def test_rejects_unknown_gp(self):
        with self.assertRaisesRegex(ValueError, "unknown"):
            calculate_explicit_race_distance_km_v271("Monaco", 70)


if __name__ == "__main__":
    unittest.main(verbosity=2)
