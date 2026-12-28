import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V120.f1_car_potential_generator_v120 import calculate_team_gp_car_potential_v120
from V132.f1_detailed_portion_chrono_v132 import (
    build_detailed_base_chrono_matrix_v132,
    build_detailed_team_car_chrono_matrix_v132,
    calculate_detailed_circuit_base_chrono_v132,
    calculate_team_car_chrono_v132,
    load_detailed_portion_geometry_v132,
)


class V132DetailedPortionChronoTests(unittest.TestCase):
    def test_exact_18_gp_1350_portion_source_is_loaded(self):
        data = load_detailed_portion_geometry_v132()
        self.assertEqual(data["portion_count"], 1350)
        self.assertEqual(set(data["portions_by_gp"]), set(OFFICIAL_GPS))
        self.assertEqual(len(data["circuit_metadata"]), 18)
        self.assertEqual(data["portion_counts"]["Abu Dhabi"], 112)
        self.assertEqual(data["portion_counts"]["Imola"], 14)
        self.assertEqual(data["portion_counts"]["Hockenheim"], 74)
        self.assertEqual(data["portion_counts"]["Nürburgring"], 82)

    def test_detailed_portion_lengths_reconcile_to_centerline(self):
        data = load_detailed_portion_geometry_v132()
        for gp, rows in data["portions_by_gp"].items():
            total = sum(row["length_m"] for row in rows)
            centerline = data["circuit_metadata"][gp]["centerline_length_m"]
            self.assertLessEqual(abs(total - centerline), 1.0, gp)

    def test_all_18_base_chronos_retain_approved_anchor_offset(self):
        rows = build_detailed_base_chrono_matrix_v132()
        self.assertEqual(len(rows), 18)
        by_gp = {row["gp"]: row for row in rows}
        self.assertEqual(by_gp["Hockenheim"]["anchor_source_year"], 2018)
        self.assertEqual(by_gp["Hockenheim"]["anchor_session"], "Q2")
        self.assertEqual(by_gp["Nürburgring"]["anchor_source_year"], 2020)
        self.assertEqual(by_gp["Nürburgring"]["anchor_session"], "Q2")
        for row in rows:
            self.assertAlmostEqual(row["base_chrono_s"], row["anchor_qualifying_lap_s"] - 1.0, places=10)
            self.assertAlmostEqual(sum(row["segment_times_s"].values()), row["base_chrono_s"], places=8)
            self.assertEqual(set(row["segment_times_s"]), {"slow", "medium", "fast", "straight"})
            self.assertEqual(row["status"], "detailed_portion_distance_with_provisional_category_speed_distribution")

    def test_geometry_quality_caveats_are_preserved(self):
        abu = calculate_detailed_circuit_base_chrono_v132("Abu Dhabi")
        zand = calculate_detailed_circuit_base_chrono_v132("Zandvoort")
        imola = load_detailed_portion_geometry_v132()["circuit_metadata"]["Imola"]
        self.assertAlmostEqual(abu["source_length_difference_vs_geojson_pct"], 5.029, places=3)
        self.assertAlmostEqual(zand["source_length_difference_vs_geojson_pct"], 1.35, places=2)
        self.assertTrue(any("layout à contrôler" in item for item in abu["geometry_warnings"]))
        self.assertTrue(any("layout à contrôler" in item for item in zand["geometry_warnings"]))
        self.assertIn("COARSE", imola["quality_note"])
        self.assertTrue(any("COARSE" in item for item in calculate_detailed_circuit_base_chrono_v132("Imola")["geometry_warnings"]))
        self.assertEqual(abu["portion_count"], 112)

    def test_v120_vehicle_correction_is_unchanged(self):
        for gp in ("Abu Dhabi", "Monza", "Zandvoort", "Bahreïn"):
            for team in OFFICIAL_TEAMS:
                row = calculate_team_car_chrono_v132(team, gp)
                approved = calculate_team_gp_car_potential_v120(team, gp)
                self.assertAlmostEqual(row["car_gain_s_per_lap"], approved["car_gain_s_per_lap"], places=12)
                self.assertAlmostEqual(row["chrono_after_car_s"], row["base_chrono_s"] - approved["car_gain_s_per_lap"], places=12)

    def test_full_vehicle_matrix_is_108_cells(self):
        rows = build_detailed_team_car_chrono_matrix_v132()
        self.assertEqual(len(rows), 108)
        self.assertEqual({row["team"] for row in rows}, set(OFFICIAL_TEAMS))
        self.assertEqual({row["gp"] for row in rows}, set(OFFICIAL_GPS))


if __name__ == "__main__":
    unittest.main()
