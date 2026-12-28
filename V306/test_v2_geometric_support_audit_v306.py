import copy
import json
import unittest
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V306.v2_geometric_support_audit_v306 import GEOMETRY_PATH, audit_v2_geometric_support_v306

class V2GeometricSupportV306Tests(unittest.TestCase):
    def test_geometry_source_covers_exact_official_18_gp_calendar(self):
        report = audit_v2_geometric_support_v306()
        self.assertEqual(report["official_game_circuit_count"], 18)
        self.assertEqual(report["geometry_circuit_count"], 18)
        self.assertTrue(report["geometry_coverage_complete"])
        self.assertEqual([row["game_gp"] for row in report["per_circuit_geometry"]], list(OFFICIAL_GPS))
        self.assertLessEqual(report["max_absolute_geometry_length_deviation_pct"], 0.4)
        self.assertGreater(report["total_geometry_portions"], 0)
        deviations = [row["length_deviation_pct"] for row in report["per_circuit_geometry"]]
        self.assertTrue(any(value < 0 for value in deviations))
        self.assertTrue(any(value > 0 for value in deviations))

    def test_geometry_does_not_close_missing_telemetry_or_create_events(self):
        report = audit_v2_geometric_support_v306()
        self.assertEqual(report["telemetry_circuit_count"], 11)
        self.assertEqual(report["telemetry_missing_circuit_count"], 7)
        self.assertEqual(set(report["telemetry_missing_game_gps"]), {
            "Mexico", "Brazil", "Australia", "Hockenheim", "Nürburgring", "Zandvoort", "Chine"
        })
        self.assertFalse(report["geometry_is_telemetry"])
        self.assertFalse(report["event_counts_inferred"])
        self.assertFalse(report["chrono_seconds_calculated"])
        self.assertFalse(report["production_coefficients_changed"])

    def test_duplicate_or_unknown_mapping_is_rejected(self):
        source = json.loads(GEOMETRY_PATH.read_text(encoding="utf-8"))
        duplicate = copy.deepcopy(source)
        duplicate["circuits"].append(copy.deepcopy(source["circuits"][0]))
        with self.assertRaises(ValueError):
            audit_v2_geometric_support_v306(duplicate)
        unknown = copy.deepcopy(source)
        unknown["circuits"][0]["game_gp"] = "Monaco"
        with self.assertRaises(ValueError):
            audit_v2_geometric_support_v306(unknown)

    def test_negative_physical_length_and_nonfinite_values_are_rejected(self):
        source = json.loads(GEOMETRY_PATH.read_text(encoding="utf-8"))
        negative = copy.deepcopy(source)
        negative["circuits"][0]["fast_corner_m"] = -1
        with self.assertRaises(ValueError):
            audit_v2_geometric_support_v306(negative)
        nonfinite = copy.deepcopy(source)
        nonfinite["circuits"][0]["length_deviation_pct"] = float("nan")
        with self.assertRaises(ValueError):
            audit_v2_geometric_support_v306(nonfinite)

if __name__ == "__main__":
    unittest.main()
