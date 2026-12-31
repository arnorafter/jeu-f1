import unittest
from unittest.mock import patch

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V118.f1_new_game_readiness_v118 import (
    SETUP_PARAMETERS_V118, build_new_game_readiness_v118,
)


class V118NewGameReadinessTests(unittest.TestCase):
    def test_reports_real_roster_and_calendar_without_claiming_ready(self):
        report = build_new_game_readiness_v118()
        self.assertEqual(report["driver_count"], 18)
        self.assertEqual(report["team_count"], 6)
        self.assertEqual(report["grand_prix_count"], 18)
        self.assertFalse(report["ready_for_simulation"])
        self.assertFalse(report["simulation_started"])
        self.assertEqual(report["generation_policy"], "fail_closed_no_unapproved_defaults")

    def test_lists_all_eight_validated_setup_parameters(self):
        self.assertEqual(len(SETUP_PARAMETERS_V118), 8)
        self.assertEqual(SETUP_PARAMETERS_V118,
            ("front_wing", "rear_wing", "ride_height", "engine_race_mode",
             "engine_qualifying_mode", "suspension", "brake_balance", "differential"))

    def test_approved_static_car_potential_is_now_available(self):
        report = build_new_game_readiness_v118()
        car = next(item for item in report["checks"] if item["key"] == "car_potential")
        self.assertEqual(car["status"], "available")
        self.assertEqual(report["car_potential_cells_count"], 108)

    def test_missing_and_partial_inputs_are_explicit(self):
        report = build_new_game_readiness_v118()
        self.assertEqual(set(report["missing_categories"]),
                         {"incident_policy"})
        checks = {item["key"]: item for item in report["checks"]}
        self.assertEqual(checks["base_pace"]["status"], "available")
        self.assertEqual(checks["driver_pace"]["status"], "available")
        self.assertIn("V318", checks["driver_pace"]["source"])
        self.assertIn("V319", checks["driver_pace"]["source"])
        self.assertEqual(report["driver_pace_calibration_version"], "V318")
        self.assertEqual(report["driver_pace_bridge_version"], "V319")
        self.assertEqual(report["driver_pace_driver_gp_rows"], 324)
        self.assertEqual(report["base_chrono_count"], 18)
        self.assertIn("circuit_geometry", report["partial_categories"])
        self.assertIn("settings", report["partial_categories"])
        self.assertIn("tyre_strategy", report["partial_categories"])
        self.assertIn("weather_safety_car", report["partial_categories"])

    def test_race_distance_and_tactical_fuel_are_now_integrated(self):
        report = build_new_game_readiness_v118()
        checks = {item["key"]: item for item in report["checks"]}
        self.assertEqual(checks["race_distance"]["status"], "available")
        self.assertIn("V272", checks["race_distance"]["source"])
        self.assertEqual(checks["fuel"]["status"], "available")
        self.assertIn("V282", checks["fuel"]["source"])
        self.assertFalse(report["ready_for_simulation"])

    def test_rejects_reordered_or_malformed_v272_race_distance_references(self):
        valid = {
            "gp": "Abu Dhabi", "race_laps": 58, "race_distance_km": 306.183,
            "circuit_length_km": 5.281, "source_url": "https://example.test/gp",
        }
        reordered = [dict(valid, gp=gp) for gp in reversed(OFFICIAL_GPS)]
        with patch("V118.f1_new_game_readiness_v118.get_official_race_distance_v272",
                   side_effect=reordered):
            with self.assertRaisesRegex(ValueError, "official Grand Prix order"):
                build_new_game_readiness_v118()

        for field, value in (("race_distance_km", float("nan")),
                             ("circuit_length_km", True),
                             ("source_url", "http://example.test/gp"),
                             ("source_url", "https://"),
                             ("source_url", "https:///gp"),
                             ("source_url", "https://example.test:bad/gp"),
                             ("source_url", "https://example.test:99999/gp"),
                             ("source_url", "https://[::1/gp"),
                             ("source_url", "https://user:pass@example.test/gp"),
                             ("race_laps", True)):
            rows = [dict(valid, gp=gp) for gp in OFFICIAL_GPS]
            rows[0][field] = value
            with self.subTest(field=field, value=value), patch(
                "V118.f1_new_game_readiness_v118.get_official_race_distance_v272",
                side_effect=rows,
            ):
                with self.assertRaisesRegex(ValueError, "V272 race-distance reference"):
                    build_new_game_readiness_v118()

    def test_never_returns_synthetic_defaults_for_engine_inputs(self):
        serialized = str(build_new_game_readiness_v118())
        for forbidden in ("base_lap_time_s", "initial_fuel_kg", "race_laps", "pit_lane_loss_s"):
            self.assertNotIn(forbidden, serialized)

    def test_fails_closed_if_geometry_is_incomplete(self):
        with patch("V118.f1_new_game_readiness_v118.load_simplified_circuit_geometry_v115",
                   return_value=()):
            with self.assertRaisesRegex(ValueError, "18 geometry"):
                build_new_game_readiness_v118()


if __name__ == "__main__":
    unittest.main()
