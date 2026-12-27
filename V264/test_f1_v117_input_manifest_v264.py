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
        self.assertEqual(manifest["unresolved_field_instances"], 180)
        for driver in manifest["drivers"]:
            self.assertEqual(len(driver["fields"]), 6)
            self.assertTrue(driver["driver"])
            self.assertTrue(driver["team"])
            self.assertTrue(all("value" not in field for field in driver["fields"]))
        for gp in manifest["rounds"]:
            self.assertEqual(len(gp["fields"]), 12)
            self.assertTrue(gp["gp"])
            self.assertEqual(next(field["value"] for field in gp["fields"] if field["key"] == "race_laps"), {"Abu Dhabi": 58, "Mexico": 71, "Canada": 70, "Brazil": 71, "Australia": 58, "Silverstone": 52, "Monza": 53, "Imola": 63, "Espagne": 66, "Autriche": 71, "Hockenheim": 67, "Nürburgring": 60, "Zandvoort": 72, "Japon": 53, "Belgique": 44, "Bahreïn": 57, "États-Unis": 56, "Chine": 56}[gp["gp"]])
            self.assertGreater(next(field["value"] for field in gp["fields"] if field["key"] == "race_distance_km"), 0)
            self.assertGreater(next(field["value"] for field in gp["fields"] if field["key"] == "circuit_length_official_km"), 0)
            self.assertGreater(next(field["value"] for field in gp["fields"] if field["key"] == "fuel_reference_kg_normal_dry"), 0)
            self.assertTrue(all("value" not in field for field in gp["fields"] if field["key"] not in ("race_laps", "race_distance_km", "circuit_length_official_km", "fuel_reference_kg_normal_dry")))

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

    def test_seed_is_the_only_auto_assignable_round_field(self):
        manifest = build_v117_input_manifest_v264()
        self.assertEqual(manifest["status_counts"]["auto_assignable"], 18)
        self.assertEqual(next(field["key"] for field in manifest["round_fields"] if field["status"] == "auto_assignable"), "seed")
        self.assertEqual(next(field["status"] for field in manifest["round_fields"] if field["key"] == "seed"), "auto_assignable")

    def test_safety_car_requires_dynamic_policy_not_a_fixed_schedule(self):
        manifest = build_v117_input_manifest_v264()
        field = next(item for item in manifest["round_fields"] if item["key"] == "safety_car")
        self.assertEqual(field["status"], "requires_dynamic_policy")
        self.assertIn("dynamique", field["detail"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
