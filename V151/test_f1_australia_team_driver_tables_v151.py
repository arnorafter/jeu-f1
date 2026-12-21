import json
import unittest

from V151.f1_australia_team_driver_tables_v151 import build_australia_team_driver_tables_v151


class AustraliaTeamDriverTablesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_australia_team_driver_tables_v151()

    def test_six_official_teams_and_real_chronos(self):
        rows = self.report["six_team_chronos"]
        self.assertEqual(len(rows), 6)
        self.assertEqual({row["team"] for row in rows}, {"Ferrari", "McLaren", "Mercedes", "Benetton", "Williams", "Red Bull"})
        self.assertTrue(all(isinstance(row["car_chrono_s"], (int, float)) for row in rows))

    def test_all_three_ferrari_drivers_same_car_but_distinct_profiles(self):
        data = self.report["same_team_driver_comparison"]
        self.assertEqual(len(data["drivers"]), 3)
        self.assertEqual(len({row["driver"] for row in data["drivers"]}), 3)
        self.assertEqual(len({row["same_car_chrono_s"] for row in data["drivers"]}), 1)
        self.assertTrue(all(len(row["attributes"]) == 12 for row in data["drivers"]))
        self.assertFalse(data["driver_time_effect_available"])

    def test_print_user_facing_tables(self):
        print("V151_AUSTRALIA_TEAM_DRIVER_TABLES=" + json.dumps(self.report, ensure_ascii=False))

if __name__ == "__main__":
    unittest.main()
