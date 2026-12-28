import json
import unittest
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V306.v2_geometric_support_audit_v306 import GEOMETRY_PATH, audit_v2_geometric_support_v306
class V2GeometricSupportV306Tests(unittest.TestCase):
 def test_geometry_source_covers_exact_official_18_gp_calendar(self):
  r=audit_v2_geometric_support_v306()
  self.assertEqual(r["official_game_circuit_count"],18); self.assertEqual(r["geometry_circuit_count"],18)
  self.assertTrue(r["geometry_coverage_complete"]); self.assertEqual([x["game_gp"] for x in r["per_circuit_geometry"]],list(OFFICIAL_GPS))
  self.assertLessEqual(r["max_absolute_geometry_length_deviation_pct"],0.4); self.assertGreater(r["total_geometry_portions"],0)
 def test_geometry_does_not_close_missing_telemetry_or_create_events(self):
  r=audit_v2_geometric_support_v306()
  self.assertEqual(r["telemetry_circuit_count"],11); self.assertEqual(r["telemetry_missing_circuit_count"],7)
  self.assertEqual(set(r["telemetry_missing_game_gps"]),{"Mexico","Brazil","Australia","Hockenheim","Nürburgring","Zandvoort","Chine"})
  self.assertFalse(r["geometry_is_telemetry"]); self.assertFalse(r["event_counts_inferred"])
  self.assertFalse(r["chrono_seconds_calculated"]); self.assertFalse(r["production_coefficients_changed"])
 def test_duplicate_or_unknown_mapping_is_rejected(self):
  d=json.loads(GEOMETRY_PATH.read_text(encoding="utf-8")); dup=dict(d); dup["circuits"]=d["circuits"]+[dict(d["circuits"][0])]
  with self.assertRaises(ValueError): audit_v2_geometric_support_v306(dup)
  unk=dict(d); unk["circuits"]=[dict(x) for x in d["circuits"]]; unk["circuits"][0]["game_gp"]="Monaco"
  with self.assertRaises(ValueError): audit_v2_geometric_support_v306(unk)
if __name__=="__main__": unittest.main()
