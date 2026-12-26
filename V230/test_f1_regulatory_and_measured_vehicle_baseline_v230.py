"""V230 tests for provenance, regulatory limits and measured telemetry."""
import unittest

from V230.f1_regulatory_and_measured_vehicle_baseline_v230 import (
    load_regulatory_vehicle_baseline_v230,
    load_measured_corner_telemetry_v230,
    build_v230_vehicle_evidence_report,
)


class RegulatoryMeasuredVehicleBaselineV230Tests(unittest.TestCase):
    def test_official_2024_regulatory_constraints_are_sourced(self):
        report = load_regulatory_vehicle_baseline_v230()
        facts = report["regulatory_constraints"]
        self.assertEqual(facts["minimum_car_mass_without_fuel_kg"]["value"], 798)
        self.assertEqual(facts["minimum_power_unit_mass_kg"]["value"], 151)
        self.assertEqual(facts["ice_displacement_l"]["value"], 1.6)
        self.assertEqual(facts["ice_cylinders"]["value"], 6)
        self.assertEqual(facts["maximum_fuel_mass_flow_kg_per_hour"]["value"], 100)
        self.assertEqual(facts["maximum_mguk_power_kw"]["value"], 120)

    def test_fia_speed_traps_are_kept_as_event_observations(self):
        report = load_regulatory_vehicle_baseline_v230()
        traps = {row["circuit"]: row for row in report["observed_fia_race_speed_traps"]}
        self.assertEqual(traps["Australia"]["speed_trap_kmh"], 326.8)
        self.assertEqual(traps["Monza"]["speed_trap_kmh"], 357.1)
        self.assertIn("not a controlled terminal-speed", traps["Monza"]["interpretation"])

    def test_measured_telemetry_covers_seven_circuits_and_42_features(self):
        report = load_measured_corner_telemetry_v230()
        self.assertEqual(report["circuit_count"], 7)
        self.assertEqual(report["feature_count"], 42)
        self.assertEqual(report["circuits"], [
            "Bahrain", "Silverstone", "Spa", "Canada", "Japan", "Monza", "Austria"
        ])

    def test_unknown_vehicle_physics_are_not_claimed(self):
        report = build_v230_vehicle_evidence_report()
        self.assertEqual(report["team_specific_power_and_torque"], "NOT_PUBLICLY_VERIFIED")
        self.assertEqual(report["team_specific_drag_downforce_and_mass"], "NOT_PUBLICLY_VERIFIED")
        self.assertFalse(report["physical_force_calibration_ready"])
        self.assertFalse(report["governance"]["v228_physical_values_fabricated"])

    def test_measured_speeds_are_bounded_and_throttle_valid(self):
        rows = load_measured_corner_telemetry_v230()["rows"]
        self.assertTrue(all(0 <= row["mean_speed_kmh"] <= 360 for row in rows))
        self.assertTrue(all(0 <= row["mean_throttle_pct"] <= 100 for row in rows))


if __name__ == "__main__":
    unittest.main()
