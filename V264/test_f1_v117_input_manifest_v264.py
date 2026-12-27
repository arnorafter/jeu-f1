import unittest

from V264.f1_v117_input_manifest_v264 import build_v117_input_manifest_v264


class V117InputManifestV264Tests(unittest.TestCase):
    def test_lists_every_driver_and_round_input_without_fabricated_values(self):
        manifest = build_v117_input_manifest_v264()
        self.assertEqual(manifest["driver_count"], 18)
        self.assertEqual(manifest["team_count"], 6)
        self.assertEqual(manifest["grand_prix_count"], 18)
        self.assertEqual(len(manifest["drivers"]), 18)
        self.assertEqual(len(manifest["rounds"]), 18)
        self.assertFalse(manifest["ready_for_simulation"])
        self.assertFalse(manifest["simulation_started"])
        self.assertEqual(manifest["generation_policy"], "explicit_sources_only_no_unapproved_defaults")
        self.assertEqual(manifest["unresolved_field_instances"], 162)
        for driver in manifest["drivers"]:
            self.assertEqual(len(driver["fields"]), 6)
            self.assertTrue(driver["driver"])
            self.assertTrue(driver["team"])
            self.assertTrue(all("value" not in field for field in driver["fields"]))
        for gp in manifest["rounds"]:
            self.assertEqual(len(gp["fields"]), 9)
            self.assertTrue(gp["gp"])
            geometry = next(field for field in gp["fields"] if field["key"] == "lap_length_km")
            self.assertIsInstance(geometry["value"], (int, float))
            self.assertEqual(geometry["value_unit"], "km")
            self.assertEqual(geometry["value_scope"], "geometry_only_not_race_calibration")
            laps = next(field for field in gp["fields"] if field["key"] == "race_laps")
            self.assertIsInstance(laps["value"], int)
            self.assertGreater(laps["reference_race_distance_km"], 0)
            self.assertIn(laps["reference_year"], (2019, 2020, 2025, 2026))
            self.assertTrue(laps["source_url"].startswith("https://"))
            self.assertTrue(all("value" not in field for field in gp["fields"] if field["key"] not in ("lap_length_km", "race_laps")))

    def test_race_fuel_is_auto_calculated_by_v279_before_simulation(self):
        manifest = build_v117_input_manifest_v264()
        field = next(item for item in manifest["driver_fields"] if item["key"] == "initial_fuel_kg")
        self.assertEqual(field["status"], "auto_assignable")
        self.assertIn("V279/V280", field["source"])
        self.assertIn("avant toute simulation", field["detail"])
        self.assertEqual(manifest["status_counts"]["auto_assignable"], 36)
        self.assertFalse(manifest["ready_for_simulation"])

    def test_each_round_exposes_geometry_length_without_inventing_race_distance(self):
        manifest = build_v117_input_manifest_v264()
        field = next(item for item in manifest["round_fields"] if item["key"] == "lap_length_km")
        self.assertEqual(field["status"], "available")
        self.assertIn("V115", field["source"])
        self.assertIn("V272", field["detail"])
        self.assertEqual(manifest["grand_prix_count"], 18)
        self.assertFalse(manifest["ready_for_simulation"])

    def test_v272_official_race_laps_are_available_for_all_18_gps(self):
        manifest = build_v117_input_manifest_v264()
        laps = [next(field for field in gp["fields"] if field["key"] == "race_laps")
                for gp in manifest["rounds"]]
        self.assertEqual(len(laps), 18)
        self.assertTrue(all(field["status"] == "available" for field in laps))
        self.assertTrue(all(type(field["value"]) is int for field in laps))
        self.assertTrue(all(field["source_url"].startswith("https://") for field in laps))

    def test_seed_is_auto_assignable_for_each_round(self):
        manifest = build_v117_input_manifest_v264()
        self.assertEqual(manifest["status_counts"]["auto_assignable"], 36)
        seed_field = next(field for field in manifest["round_fields"] if field["key"] == "seed")
        fuel_field = next(field for field in manifest["driver_fields"] if field["key"] == "initial_fuel_kg")
        self.assertEqual(seed_field["status"], "auto_assignable")
        self.assertEqual(fuel_field["status"], "auto_assignable")

    def test_safety_car_requires_dynamic_policy_not_a_fixed_schedule(self):
        manifest = build_v117_input_manifest_v264()
        field = next(item for item in manifest["round_fields"] if item["key"] == "safety_car")
        self.assertEqual(field["status"], "requires_dynamic_policy")
        self.assertIn("dynamique", field["detail"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
