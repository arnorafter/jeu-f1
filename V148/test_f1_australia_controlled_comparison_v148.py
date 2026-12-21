import unittest

from V148.f1_australia_controlled_comparison_v148 import (
    build_australia_controlled_comparison_v148,
)


class V148AustraliaControlledComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build_australia_controlled_comparison_v148()

    def test_australia_base_has_four_reconciled_sectors(self):
        base = self.report["base"]
        self.assertEqual(set(base["sector_times_s"]), {"slow", "medium", "fast", "straight"})
        self.assertAlmostEqual(sum(base["sector_times_s"].values()), base["base_chrono_s"], places=7)

    def test_six_team_vehicle_matrix_and_controlled_pair(self):
        rows = self.report["vehicle_matrix"]
        self.assertEqual(len(rows), 6)
        pair = self.report["controlled_pair"]
        self.assertEqual(pair["teams"], ["Ferrari", "Benetton"])
        self.assertTrue(pair["same_driver_and_setup_assumption"])
        self.assertAlmostEqual(
            pair["ten_lap_projected_delta_s"],
            pair["first_vs_second_delta_s_per_lap"] * 10,
            places=12,
        )
        self.assertFalse(pair["sector_attribution_available"])

    def test_three_frozen_ferrari_driver_profiles_available_but_no_seconds_claim(self):
        profiles = self.report["driver_profile_inputs"]
        self.assertEqual(profiles["team"], "Ferrari")
        self.assertEqual(len(profiles["drivers"]), 3)
        self.assertTrue(all(len(row["attributes"]) == 12 for row in profiles["drivers"]))
        self.assertFalse(profiles["seconds_conversion_available"])

    def test_no_fabricated_ten_lap_reference_or_production_change(self):
        reference = self.report["ten_lap_six_driver_reference"]
        self.assertFalse(reference["available"])
        self.assertTrue(reference["must_not_synthesize_repeated_laps"])
        guardrails = self.report["guardrails"]
        self.assertFalse(guardrails["settings_applied"])
        self.assertFalse(guardrails["driver_seconds_effect_applied"])
        self.assertFalse(guardrails["frozen_coefficients_changed"])
        self.assertFalse(guardrails["production_physics_changed"])
        self.assertFalse(guardrails["simulation_claimed"])


if __name__ == "__main__":
    unittest.main()
