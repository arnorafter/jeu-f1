import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V120.f1_car_potential_generator_v120 import calculate_team_gp_car_potential_v120
from V130.f1_circuit_base_chrono_v130 import (
    build_base_chrono_matrix_v130,
    build_team_car_chrono_matrix_v130,
    calculate_circuit_base_chrono_v130,
    calculate_team_car_chrono_v130,
    load_base_chrono_reference_v130,
)


class V130CircuitBaseChronoTests(unittest.TestCase):
    def test_all_18_circuits_have_approved_qualifying_anchors(self):
        data = load_base_chrono_reference_v130()
        self.assertEqual(len(data["circuits"]), 18)
        self.assertEqual(data["missing_circuits"], [])
        self.assertEqual(len(build_base_chrono_matrix_v130()), 18)
        self.assertEqual(data["circuits"]["Hockenheim"]["best_qualifying_lap_s"], 72.149)
        self.assertEqual(data["circuits"]["Hockenheim"]["anchor_source_year"], 2019)
        self.assertEqual(data["circuits"]["Hockenheim"]["anchor_session"], "Q2")
        self.assertEqual(data["circuits"]["Nürburgring"]["best_qualifying_lap_s"], 85.390)
        self.assertEqual(data["circuits"]["Nürburgring"]["anchor_source_year"], 2020)
        self.assertEqual(data["circuits"]["Nürburgring"]["anchor_session"], "Q2")

    def test_four_physical_segments_reconcile_to_perfect_car_base(self):
        for row in build_base_chrono_matrix_v130():
            self.assertEqual(set(row["segment_times_s"]), {"slow", "medium", "fast", "straight"})
            self.assertAlmostEqual(sum(row["segment_times_s"].values()), row["base_chrono_s"], places=8)
            self.assertAlmostEqual(row["base_chrono_s"], row["anchor_qualifying_lap_s"] - 1.0, places=8)
            self.assertEqual(row["overlay_exposures"], ["braking", "traction"])

    def test_v120_gain_reduces_time_and_loss_increases_time(self):
        for gp in ("Abu Dhabi", "Monza", "Zandvoort", "Bahreïn"):
            for team in OFFICIAL_TEAMS:
                row = calculate_team_car_chrono_v130(team, gp)
                source = calculate_team_gp_car_potential_v120(team, gp)
                self.assertAlmostEqual(row["car_gain_s_per_lap"], source["car_gain_s_per_lap"], places=12)
                self.assertAlmostEqual(row["chrono_after_car_s"], row["base_chrono_s"] - source["car_gain_s_per_lap"], places=12)

    def test_complete_team_matrix_contains_108_cells(self):
        rows = build_team_car_chrono_matrix_v130()
        self.assertEqual(len(rows), 108)
        self.assertEqual({row["team"] for row in rows}, set(OFFICIAL_TEAMS))
        self.assertEqual({row["gp"] for row in rows}, set(OFFICIAL_GPS))


if __name__ == "__main__":
    unittest.main()
