import json
from pathlib import Path
import unittest

from V145.f1_australia_brake_throttle_overlay_v145 import _load_car_data
from V170.f1_telemetry_source_inventory_v170 import (
    build_telemetry_source_inventory_v170,
    summarize_car_data_lap_v170,
)


class V170TelemetryInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = _load_car_data()
        cls.report = build_telemetry_source_inventory_v170(cls.payload)

    def test_game_target_is_our_18_driver_roster_not_2024_sample(self):
        manifest = json.loads(Path("V170/game_roster_18_target_v170.json").read_text())
        drivers = [driver for team in manifest["teams"] for driver in team["drivers"]]
        self.assertEqual(len(drivers), 18)
        self.assertEqual(len(set(drivers)), 18)
        self.assertEqual(manifest["target_driver_count"], 18)
        self.assertEqual(len(manifest["lap_time_direct_characteristics"]), 6)
        self.assertIn("Michael Schumacher", drivers)
        self.assertIn("Damon Hill", drivers)
        self.assertNotIn(1, drivers)

    def test_exact_archived_six_laps(self):
        self.assertEqual(self.report["lap_count"], 6)
        self.assertEqual(self.report["drivers"], [1, 4, 11, 16, 55, 81])
        self.assertEqual(sum(x["sample_count"] for x in self.report["lap_summaries"]),
                         sum(len(x["samples"]) for x in self.payload["laps"]))

    def test_acceleration_is_derived_only_from_speed_and_time(self):
        for row in self.report["lap_summaries"]:
            self.assertEqual(row["derived_channel"],
                             "longitudinal_acceleration_from_speed_derivative")
            self.assertGreater(row["valid_interval_count"], 0)
            self.assertLessEqual(row["acceleration_proxy_mps2"]["p05"],
                                 row["acceleration_proxy_mps2"]["median"])
            self.assertLessEqual(row["acceleration_proxy_mps2"]["median"],
                                 row["acceleration_proxy_mps2"]["p95"])
            self.assertFalse(row["force_inference_allowed"])

    def test_archive_coverage_and_missing_physics_inputs_are_explicit(self):
        bulk = self.report["bulk_2024_archive"]
        self.assertEqual(bulk["sessions"], 30)
        self.assertEqual(bulk["rows"], 663877)
        self.assertFalse(bulk["contains_high_frequency_car_data"])
        self.assertFalse(bulk["contains_high_frequency_location"])
        self.assertIn("wheel_torque",
                      self.report["lap_summaries"][0]["not_available_from_this_archive"])

    def test_bad_timestamps_are_rejected(self):
        broken = {"driver_number": 99, "lap_number": 1,
                  "samples": [[0, 100, 0, 100, 5], [200, 110, 0, 100, 5],
                              [200, 120, 0, 100, 5]]}
        with self.assertRaises(ValueError):
            summarize_car_data_lap_v170(broken)

    def test_no_production_physics_changes(self):
        self.assertFalse(self.report["production_changes"])
        self.assertFalse(self.report["synthetic_data_used"])


if __name__ == "__main__":
    unittest.main()
