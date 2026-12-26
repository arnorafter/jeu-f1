from __future__ import annotations
import json
import unittest
from pathlib import Path
from V248.full_scale_setup_optima_v248 import (
    build_initial_season_v248, build_next_season_v248, build_weather_snapshot_v248,
    validate_full_scale_snapshots_v248,
)
ROOT = Path(__file__).resolve().parents[1]
def read(path): return json.loads(path.read_text(encoding="utf-8"))
class FullScaleSetupOptimaV248Tests(unittest.TestCase):
    def test_committed_snapshots_cover_all_18_gps_and_144_targets_each(self):
        snapshots = {
            "DRY": read(ROOT/"V248"/"seasonal_optima_2027.json"),
            "WET": read(ROOT/"V249"/"optima_wet_2027.json"),
            "SOAKED": read(ROOT/"V250"/"optima_soaked_2027.json"),
        }
        report = validate_full_scale_snapshots_v248(snapshots)
        self.assertEqual(report["total_targets"], 432)
        self.assertEqual(report["minimum"], 0)
        self.assertEqual(report["maximum"], 100)
        self.assertGreater(report["below_20"], 0)
        self.assertGreater(report["above_80"], 0)
    def test_dry_values_have_real_low_and_high_optima(self):
        dry = read(ROOT/"V248"/"seasonal_optima_2027.json")
        values = [t["optimal_value"] for c in dry["circuits"] for t in c["targets"]]
        self.assertIn(10, values)
        self.assertIn(95, values)
        self.assertTrue(all(0 <= v <= 100 for v in values))
    def test_weather_snapshots_are_reproducible_from_dry_baseline(self):
        dry = read(ROOT/"V248"/"seasonal_optima_2027.json")
        geometries = read(ROOT/"V115"/"circuit_geometry_v115.json")["circuits"]
        self.assertEqual(build_initial_season_v248(geometries), dry)
        self.assertEqual(build_weather_snapshot_v248(dry, "WET"), read(ROOT/"V249"/"optima_wet_2027.json"))
        self.assertEqual(build_weather_snapshot_v248(dry, "SOAKED"), read(ROOT/"V250"/"optima_soaked_2027.json"))
    def test_soaked_downforce_and_ride_height_exceed_wet(self):
        wet = read(ROOT/"V249"/"optima_wet_2027.json")
        soaked = read(ROOT/"V250"/"optima_soaked_2027.json")
        by_gp = {c["gp"]: {t["parameter"]:t["optimal_value"] for t in c["targets"]} for c in wet["circuits"]}
        for c in soaked["circuits"]:
            values = {t["parameter"]:t["optimal_value"] for t in c["targets"]}
            for p in ("front_wing","rear_wing","ride_height"):
                self.assertGreater(values[p], by_gp[c["gp"]][p])
    def test_each_control_changes_by_two_to_eight_points_without_mutating_history(self):
        import copy
        previous = read(ROOT/"V248"/"seasonal_optima_2027.json")
        before = copy.deepcopy(previous)
        following = build_next_season_v248(previous, 2028)
        self.assertEqual(previous, before)
        old = {c["gp"]:{t["parameter"]:t["optimal_value"] for t in c["targets"]} for c in previous["circuits"]}
        for circuit in following["circuits"]:
            for target in circuit["targets"]:
                delta = target["optimal_value"] - old[circuit["gp"]][target["parameter"]]
                self.assertIn(abs(delta), range(2,9))
    def test_all_values_remain_integer_points_on_full_slider_scale(self):
        for path in ("V248/seasonal_optima_2027.json","V249/optima_wet_2027.json","V250/optima_soaked_2027.json"):
            snapshot=read(ROOT/path)
            for c in snapshot["circuits"]:
                for t in c["targets"]:
                    self.assertIsInstance(t["optimal_value"],int)
                    self.assertGreaterEqual(t["optimal_value"],0)
                    self.assertLessEqual(t["optimal_value"],100)
if __name__=="__main__": unittest.main()
