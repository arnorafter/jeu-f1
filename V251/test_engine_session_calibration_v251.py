from __future__ import annotations
import json
import unittest
from pathlib import Path
from V251.engine_session_calibration_v251 import build_engine_session_targets_v251
ROOT=Path(__file__).resolve().parents[1]
def read(path): return json.loads(path.read_text(encoding="utf-8"))
class EngineSessionCalibrationV251Tests(unittest.TestCase):
    def test_216_records_match_the_approved_seven_point_rule(self):
        snapshots={"DRY":read(ROOT/"V248"/"seasonal_optima_2027.json"),"WET":read(ROOT/"V249"/"optima_wet_2027.json"),"SOAKED":read(ROOT/"V250"/"optima_soaked_2027.json")}
        actual=read(ROOT/"V251"/"engine_session_targets_2027.json")
        self.assertEqual(build_engine_session_targets_v251(snapshots),actual)
        self.assertEqual(len(actual["records"]),216)
        self.assertTrue(all(0<=r["optimal_value"]<=100 for r in actual["records"]))
        by={(r["gp"],r["weather"],r["parameter"],r["session"]):r["optimal_value"] for r in actual["records"]}
        for gp in {r["gp"] for r in actual["records"]}:
            for weather in ("DRY","WET","SOAKED"):
                for parameter in ("engine_race_mode","engine_qualifying_mode"):
                    self.assertEqual(abs(by[(gp,weather,parameter,"QUALIFYING")]-by[(gp,weather,parameter,"RACE")]),7)
    def test_source_calibration_is_broad_and_contains_low_values(self):
        actual=read(ROOT/"V251"/"engine_session_targets_2027.json")
        values=[r["optimal_value"] for r in actual["records"]]
        self.assertLess(min(values),10)
        self.assertGreater(max(values),80)
if __name__=="__main__": unittest.main()
