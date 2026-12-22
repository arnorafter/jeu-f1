import json
import unittest
from pathlib import Path

from V175.f1_geometry_telemetry_crosscheck_v175 import audit_geometry_telemetry_crosscheck_v175

MANIFEST = Path(__file__).with_name("geometry_telemetry_crosscheck_v175.json")


class V175GeometryTelemetryCrosscheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.result = audit_geometry_telemetry_crosscheck_v175(cls.data)

    def test_exact_13_continuous_circuits(self):
        self.assertEqual(self.result["circuits"], 13)
        self.assertEqual(len({r["circuit"] for r in self.data["rows"]}), 13)

    def test_braking_geometry_proxy_does_not_track_measured_brake_distance(self):
        self.assertAlmostEqual(self.result["braking_pearson_r"], -0.047079785, places=6)
        self.assertGreater(self.result["braking_p_value"], 0.05)

    def test_acceleration_geometry_proxy_is_not_a_validated_calibration(self):
        self.assertAlmostEqual(self.result["acceleration_pearson_r"], 0.470469607, places=6)
        self.assertGreater(self.result["acceleration_p_value"], 0.05)

    def test_aggregate_only_and_missing_circuits_are_excluded(self):
        self.assertEqual(len(self.data["scope"]["circuits_with_aggregate_only_telemetry_excluded"]), 3)
        self.assertEqual(len(self.data["scope"]["circuits_without_continuous_telemetry_excluded"]), 2)

    def test_no_game_driver_substitution_or_coefficients(self):
        self.assertFalse(self.data["scope"]["game_driver_scores_used"])
        self.assertFalse(self.data["scope"]["2024_drivers_substituted_into_game_roster"])
        self.assertFalse(self.result["coefficients_modified"])
        self.assertFalse(self.result["pilot_seconds_calculated"])


if __name__ == "__main__":
    unittest.main()
