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
        self.assertEqual(manifest["unresolved_field_instances"], 126)
        self.assertEqual(manifest["status_counts"]["optional_no_deployment"], 18)
        self.assertEqual(manifest["status_counts"]["engine_default"], 36)
        for driver in manifest["drivers"]:
            self.assertEqual(len(driver["fields"]), 6)
            self.assertTrue(driver["driver"])
            self.assertTrue(driver["team"])
            for field in driver["fields"]:
                if field["status"] == "engine_default":
                    self.assertEqual(field["value_scope"], "existing_engine_default_when_input_omitted")
                else:
                    self.assertNotIn("value", field)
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

    def test_crew_and_pace_are_resolved_by_existing_v91_engine_defaults(self):
        manifest = build_v117_input_manifest_v264()
        fields = {field["key"]: field for field in manifest["driver_fields"]}
        self.assertEqual(fields["crew_skill"]["status"], "engine_default")
        self.assertEqual(fields["crew_skill"]["value"], 70)
        self.assertEqual(fields["pace_variation_s"]["status"], "engine_default")
        self.assertEqual(fields["pace_variation_s"]["value"], 0.0)
        self.assertFalse(manifest["ready_for_simulation"])

    def test_race_fuel_remains_blocked_and_is_not_confused_with_practice_fuel(self):
        manifest = build_v117_input_manifest_v264()
        field = next(item for item in manifest["driver_fields"] if item["key"] == "initial_fuel_kg")
        self.assertEqual(field["status"], "calculation_not_integrated")
        self.assertIn("V267", field["detail"])
        self.assertIn("essais libres", field["detail"])
        self.assertIn("ne constitue pas le carburant de course", field["detail"])
        self.assertFalse(manifest["ready_for_simulation"])

    def test_each_round_exposes_geometry_length_without_inventing_race_distance(self):
        manifest = build_v117_input_manifest_v264()
        field = next(item for item in manifest["round_fields"] if item["key"] == "lap_length_km")
        self.assertEqual(field["status"], "available")
        self.assertIn("V115", field["source"])
        self.assertIn("ne définit pas le nombre de tours", field["detail"])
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

    def test_seed_is_the_only_auto_assignable_round_field(self):
        manifest = build_v117_input_manifest_v264()
        self.assertEqual(manifest["status_counts"]["auto_assignable"], 18)
        seed_field = next(field for field in manifest["round_fields"] if field["key"] == "seed")
        self.assertEqual(seed_field["status"], "auto_assignable")

    def test_safety_car_is_optional_when_no_deployment_occurs(self):
        manifest = build_v117_input_manifest_v264()
        field = next(item for item in manifest["round_fields"] if item["key"] == "safety_car")
        self.assertEqual(field["status"], "optional_no_deployment")
        self.assertIn("accepte explicitement null", field["source"])
        self.assertIn("politique d'incidents dynamique", field["detail"])
        self.assertEqual(manifest["unresolved_field_instances"], 126)


if __name__ == "__main__":
    unittest.main(verbosity=2)
