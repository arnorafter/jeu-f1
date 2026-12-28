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
        self.assertEqual(manifest["generation_policy"], "approved_model_sources_only_no_external_vehicle_specs_or_unapproved_defaults")
        self.assertEqual(manifest["unresolved_field_instances"], 180)
        for driver in manifest["drivers"]:
            self.assertEqual(len(driver["fields"]), 5)
            self.assertTrue(driver["driver"])
            self.assertTrue(driver["team"])
            self.assertTrue(all("value" not in field for field in driver["fields"]))
        for gp in manifest["rounds"]:
            self.assertEqual(len(gp["fields"]), 10)
            self.assertTrue(gp["gp"])
            geometry = next(field for field in gp["fields"] if field["key"] == "lap_length_km")
            chrono = next(field for field in gp["fields"] if field["key"] == "base_lap_time_s")
            self.assertIsInstance(geometry["value"], (int, float))
            self.assertEqual(geometry["value_unit"], "km")
            self.assertEqual(geometry["value_scope"], "geometry_only_not_race_calibration")
            self.assertIsInstance(chrono["value"], (int, float))
            self.assertGreater(chrono["value"], 0)
            self.assertEqual(chrono["value_unit"], "s")
            self.assertEqual(chrono["value_scope"], "neutral_circuit_base_before_v120_vehicle_gain")
            self.assertTrue(all("value" not in field for field in gp["fields"] if field["key"] not in ("lap_length_km", "base_lap_time_s")))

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

    def test_circuit_base_chrono_is_available_without_external_vehicle_specs(self):
        manifest = build_v117_input_manifest_v264()
        field = next(item for item in manifest["round_fields"] if item["key"] == "base_lap_time_s")
        self.assertEqual(field["status"], "available")
        self.assertIn("V132", field["source"])
        self.assertIn("V120", field["detail"])
        self.assertEqual(manifest["grand_prix_count"], 18)
        self.assertFalse(manifest["ready_for_simulation"])

    def test_seed_is_the_only_auto_assignable_round_field(self):
        manifest = build_v117_input_manifest_v264()
        self.assertEqual(manifest["status_counts"]["auto_assignable"], 18)
        seed_field = next(field for field in manifest["round_fields"] if field["key"] == "seed")
        self.assertEqual(seed_field["status"], "auto_assignable")

    def test_safety_car_requires_dynamic_policy_not_a_fixed_schedule(self):
        manifest = build_v117_input_manifest_v264()
        field = next(item for item in manifest["round_fields"] if item["key"] == "safety_car")
        self.assertEqual(field["status"], "requires_dynamic_policy")
        self.assertIn("dynamique", field["detail"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
