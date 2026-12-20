import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V92.f1_vehicle_potential_v92 import calculate_vehicle_potential_v92
from V120.f1_car_potential_generator_v120 import (
    build_car_potential_matrix_v120,
    calculate_team_gp_car_potential_v120,
    get_team_car_potential_v120,
    get_gp_car_potential_v120,
    load_car_potential_calibration_v120,
)


class V120CarPotentialTests(unittest.TestCase):
    def test_loads_approved_frozen_calibration_and_complete_matrix(self):
        data = load_car_potential_calibration_v120()
        self.assertEqual(data["source"]["status"], "frozen_approved")
        self.assertEqual(len(data["grand_prix"]), 18)
        self.assertEqual(len(data["chassis_teams"]), 6)
        self.assertEqual(len(build_car_potential_matrix_v120()), 108)

    def test_recalculates_all_108_workbook_reference_cells(self):
        data = load_car_potential_calibration_v120()
        rows = build_car_potential_matrix_v120()
        self.assertEqual(tuple(dict.fromkeys(row["gp"] for row in rows)), OFFICIAL_GPS)
        self.assertEqual(set(row["team"] for row in rows), set(OFFICIAL_TEAMS))
        for row in rows:
            expected = data["grand_prix"][OFFICIAL_GPS.index(row["gp"])]["reference_by_team"][row["team"]]
            self.assertAlmostEqual(row["engine_gain_s_per_lap"], expected["engine_s_per_lap"], places=12)
            self.assertAlmostEqual(row["chassis_gain_s_per_lap"], expected["chassis_s_per_lap"], places=12)
            self.assertAlmostEqual(row["car_gain_s_per_lap"], expected["car_s_per_lap"], places=12)

    def test_each_team_has_neutral_season_average(self):
        rows = build_car_potential_matrix_v120()
        for team in OFFICIAL_TEAMS:
            values = [row["car_gain_s_per_lap"] for row in rows if row["team"] == team]
            self.assertEqual(len(values), 18)
            self.assertAlmostEqual(sum(values) / 18, 0.0, places=12)

    def test_v92_physics_adapter_matches_all_108_frozen_v120_cells(self):
        for gp in OFFICIAL_GPS:
            for team in OFFICIAL_TEAMS:
                v92 = calculate_vehicle_potential_v92(gp, team)
                v120 = calculate_team_gp_car_potential_v120(team, gp)
                self.assertAlmostEqual(
                    v92.engine_gain_s_per_lap, v120["engine_gain_s_per_lap"], places=12
                )
                self.assertAlmostEqual(
                    v92.chassis_gain_s_per_lap, v120["chassis_gain_s_per_lap"], places=12
                )
                self.assertAlmostEqual(
                    v92.total_gain_s_per_lap, v120["car_gain_s_per_lap"], places=12
                )

    def test_per_gp_lookup_returns_all_six_approved_teams(self):
        for gp in OFFICIAL_GPS:
            values = get_gp_car_potential_v120(gp)
            self.assertEqual(set(values), set(OFFICIAL_TEAMS))
            for team in OFFICIAL_TEAMS:
                expected = calculate_team_gp_car_potential_v120(team, gp)
                self.assertAlmostEqual(
                    values[team]["car_gain_s_per_lap"],
                    expected["car_gain_s_per_lap"],
                    places=12,
                )

    def test_selected_team_returns_all_18_gps_in_order(self):
        rows = get_team_car_potential_v120("Ferrari")
        self.assertEqual(tuple(row["gp"] for row in rows), OFFICIAL_GPS)
        self.assertTrue(all(row["team"] == "Ferrari" for row in rows))

    def test_sign_and_scope_are_explicit(self):
        result = calculate_team_gp_car_potential_v120("McLaren", "Abu Dhabi")
        self.assertEqual(result["scope"], "static_engine_and_chassis_only")
        self.assertEqual(result["sign_convention"], "positive_is_time_gained_negative_is_time_lost")
        self.assertAlmostEqual(result["car_gain_s_per_lap"], 0.1118043827103361, places=12)

    def test_rejects_unknown_team_or_grand_prix(self):
        with self.assertRaisesRegex(ValueError, "unknown team"):
            calculate_team_gp_car_potential_v120("Lotus", "Abu Dhabi")
        with self.assertRaisesRegex(ValueError, "unknown Grand Prix"):
            calculate_team_gp_car_potential_v120("Ferrari", "Monaco")


if __name__ == "__main__":
    unittest.main()
