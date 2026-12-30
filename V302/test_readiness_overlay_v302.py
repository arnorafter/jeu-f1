import unittest

from V302.readiness_overlay_v302 import build_new_game_readiness_v302


class V302ReadinessOverlayTests(unittest.TestCase):
    def test_reports_integrated_distance_fuel_and_neutral_chronos_as_available(self):
        report = build_new_game_readiness_v302()
        checks = {item["key"]: item for item in report["checks"]}
        self.assertEqual(checks["circuit_geometry"]["status"], "available")
        self.assertIn("neutral simplifications", checks["circuit_geometry"]["detail"])
        self.assertEqual(checks["base_pace"]["status"], "available")
        self.assertIn("V130/V132", checks["base_pace"]["source"])
        self.assertIn("18 neutral circuit", checks["base_pace"]["detail"])
        self.assertEqual(checks["race_distance"]["status"], "available")
        self.assertIn("V272", checks["race_distance"]["source"])
        self.assertEqual(checks["fuel"]["status"], "available")
        self.assertEqual(checks["settings"]["status"], "available")
        self.assertIn("54 human fiches", checks["settings"]["detail"])
        self.assertIn("432 choices", checks["settings"]["detail"])
        self.assertIn("V282", checks["fuel"]["source"])

    def test_separates_available_neutral_chronos_from_uncalibrated_driver_pace(self):
        report = build_new_game_readiness_v302()
        checks = {item["key"]: item for item in report["checks"]}
        self.assertEqual(checks["driver_pace"]["status"], "in_development")
        self.assertIn("not calibrated", checks["driver_pace"]["detail"])
        self.assertEqual(checks["incident_policy"]["status"], "missing")
        self.assertIn("no approved production", checks["incident_policy"]["detail"])

    def test_reflects_slick_rain_and_weather_integration_without_claiming_wet_tyres_or_safety_car(self):
        report = build_new_game_readiness_v302()
        checks = {item["key"]: item for item in report["checks"]}
        self.assertEqual(checks["tyre_strategy"]["status"], "in_development")
        self.assertIn("intermediate/wet", checks["tyre_strategy"]["detail"])
        self.assertEqual(checks["weather_safety_car"]["status"], "in_development")
        self.assertIn("dynamic Safety Car", checks["weather_safety_car"]["detail"])

    def test_readiness_remains_fail_closed_and_lists_only_real_missing_policy(self):
        report = build_new_game_readiness_v302()
        self.assertFalse(report["ready_for_simulation"])
        self.assertFalse(report["simulation_started"])
        self.assertEqual(report["missing_categories"], ["incident_policy"])
        self.assertEqual(report["partial_categories"], [])
        self.assertIn("driver_pace", report["development_categories"])
        self.assertEqual(report["readiness_overlay_version"], "V302")


    def test_overlay_covers_every_category_and_keeps_status_indexes_consistent(self):
        report = build_new_game_readiness_v302()
        expected_keys = {
            "roster_calendar", "circuit_geometry", "car_potential", "base_pace",
            "driver_pace", "race_distance", "fuel", "settings",
            "tyre_strategy", "weather_safety_car", "incident_policy",
        }
        checks = report["checks"]
        self.assertEqual({item["key"] for item in checks}, expected_keys)
        self.assertEqual(len(checks), len(expected_keys))
        self.assertTrue(all(item["status"] in {
            "available", "partial", "missing", "in_development",
        } for item in checks))
        self.assertEqual(
            report["missing_categories"],
            [item["key"] for item in checks if item["status"] == "missing"],
        )
        self.assertEqual(
            report["partial_categories"],
            [item["key"] for item in checks if item["status"] == "partial"],
        )
        self.assertEqual(
            report["development_categories"],
            [item["key"] for item in checks if item["status"].startswith("in_development")],
        )
        self.assertFalse(report["ready_for_simulation"])
        self.assertFalse(report["simulation_started"])
        self.assertEqual(report["generation_policy"], "fail_closed_no_unapproved_defaults")


if __name__ == "__main__":
    unittest.main()
