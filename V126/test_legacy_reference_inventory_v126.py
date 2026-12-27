import unittest

from legacy_reference_inventory_v126 import (
    load_legacy_reference_inventory_v126,
    summarize_legacy_reference_inventory_v126,
    validate_legacy_reference_inventory_v126,
)


class V126LegacyReferenceInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory = load_legacy_reference_inventory_v126()

    def test_hockenheim_2019_and_nurburgring_2020_are_qualifying_only(self):
        rows = self.inventory["legacy_qualifying"]["records"]
        self.assertEqual(sum(r["Circuit"] == "Hockenheim" for r in rows), 20)
        self.assertEqual(sum(r["Circuit"] == "Nürburgring" for r in rows), 20)
        self.assertTrue(all(r["Année"] == 2019 for r in rows if r["Circuit"] == "Hockenheim"))
        self.assertTrue(all(r["Année"] == 2020 for r in rows if r["Circuit"] == "Nürburgring"))
        self.assertTrue(all("Segment utilisé" not in row for row in rows))

    def test_missing_legacy_lap_time_is_preserved_as_null(self):
        rows = self.inventory["legacy_qualifying"]["records"]
        missing = [r for r in rows if r["Circuit"] == "Hockenheim" and r["Temps s"] is None]
        self.assertEqual(len(missing), 1)
        self.assertEqual(missing[0]["Pilote"], "VET")

    def test_legacy_sources_do_not_claim_sectors_or_continuous_telemetry(self):
        self.assertIn("no sectors", self.inventory["legacy_qualifying"]["data_limit"].lower())
        self.assertFalse(self.inventory["guardrails"]["continuous_telemetry_available_for_legacy_gps"])
        for row in self.inventory["legacy_qualifying"]["records"]:
            self.assertNotIn("S1", row)
            self.assertNotIn("S2", row)
            self.assertNotIn("S3", row)
            self.assertNotIn("Segment utilisé", row)

    def test_monaco_has_two_views_but_one_underlying_source(self):
        monaco = self.inventory["monaco_2024"]
        self.assertFalse(monaco["source_views_are_independent"])
        self.assertEqual(len(monaco["reference_a"]["records"]), 36)
        self.assertEqual(len(monaco["reference_b"]["pilot_qualifying"]), 20)
        self.assertEqual(len(monaco["reference_b"]["pilot_race_pace"]), 16)

    def test_monaco_remains_outside_approved_calendar(self):
        self.assertEqual(
            self.inventory["monaco_2024"]["approved_calendar_status"],
            "outside_18_gp_calendar",
        )
        self.assertFalse(self.inventory["guardrails"]["monaco_in_approved_18_gp_calendar"])

    def test_no_physics_or_rule_calibration_is_authorized(self):
        guards = self.inventory["guardrails"]
        self.assertFalse(guards["may_change_game_rules_or_coefficients"])
        self.assertFalse(guards["may_be_used_as_physics_calibration"])

    def test_summary_is_read_only_and_exact(self):
        summary = summarize_legacy_reference_inventory_v126(self.inventory)
        self.assertEqual(summary["hockenheim_2019_qualifying_rows"], 20)
        self.assertEqual(summary["nurburgring_2020_qualifying_rows"], 20)
        self.assertEqual(summary["monaco_2024_pilot_rows_reference_a"], 36)
        self.assertFalse(summary["monaco_is_in_18_gp_calendar"])
        self.assertFalse(summary["production_calibration_authorized"])

    def test_guardrail_mutation_is_rejected(self):
        changed = dict(self.inventory)
        changed["guardrails"] = dict(self.inventory["guardrails"])
        changed["guardrails"]["may_be_used_as_physics_calibration"] = True
        with self.assertRaises(ValueError):
            validate_legacy_reference_inventory_v126(changed)


if __name__ == "__main__":
    unittest.main(verbosity=2)
