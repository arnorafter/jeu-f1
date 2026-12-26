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
        self.assertEqual(manifest["unresolved_field_instances"], 198)
        for driver in manifest["drivers"]:
            self.assertEqual(len(driver["fields"]), 6)
            self.assertTrue(driver["driver"])
            self.assertTrue(driver["team"])
            self.assertTrue(all("value" not in field for field in driver["fields"]))
        for gp in manifest["rounds"]:
            self.assertEqual(len(gp["fields"]), 8)
            self.assertTrue(gp["gp"])
            self.assertTrue(all("value" not in field for field in gp["fields"]))

    def test_seed_is_the_only_auto_assignable_round_field(self):
        manifest = build_v117_input_manifest_v264()
        self.assertEqual(manifest["status_counts"]["auto_assignable"], 18)
        self.assertEqual(manifest["round_fields"][5]["key"], "seed")
        self.assertEqual(manifest["round_fields"][5]["status"], "auto_assignable")

    def test_safety_car_requires_dynamic_policy_not_a_fixed_schedule(self):
        manifest = build_v117_input_manifest_v264()
        field = next(item for item in manifest["round_fields"] if item["key"] == "safety_car")
        self.assertEqual(field["status"], "requires_dynamic_policy")
        self.assertIn("dynamique", field["detail"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
