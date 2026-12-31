import copy,json,unittest
from pathlib import Path
from track_centerline_calendar_coverage_v360 import SOURCE_TO_OFFICIAL_GP_V360
from full_calendar_geometry_closure_v362 import audit_full_calendar_geometry_v362,OFFICIAL_GPS_V362
ROOT=Path(__file__).resolve().parents[1]
V141=json.loads((ROOT/"V141"/"tumftm_track_centerlines_v141.json").read_text(encoding="utf-8"))
V361=json.loads((ROOT/"V361"/"expanded_missing_circuit_centerlines_v361.json").read_text(encoding="utf-8"))
class TestV362(unittest.TestCase):
 def test_all_eighteen_gps_have_source_centerline(self):
  r=audit_full_calendar_geometry_v362(V141,V361); self.assertEqual(r["mapped_centerline_count"],18); self.assertEqual(r["status"],"18_OF_18_SOURCE_CENTERLINES_PRESENT")
 def test_exact_v141_v361_split(self):
  r=audit_full_calendar_geometry_v362(V141,V361); self.assertEqual(r["v141_track_count"],12); self.assertEqual(r["v361_track_count"],6)
 def test_imola_widths_remain_unavailable(self):
  r=audit_full_calendar_geometry_v362(V141,V361); imola=next(x for x in r["mapping"] if x["official_gp"]=="Imola"); self.assertFalse(imola["widths_available"])
 def test_missing_v361_track_fails_closed(self):
  d=copy.deepcopy(V361); d["tracks"].pop()
  with self.assertRaises(ValueError): audit_full_calendar_geometry_v362(V141,d)
 def test_duplicate_gp_fails_closed(self):
  d=copy.deepcopy(V361); d["tracks"][0]["official_gp"]=d["tracks"][1]["official_gp"]
  with self.assertRaises(ValueError): audit_full_calendar_geometry_v362(V141,d)
 def test_non_finite_coordinate_fails_closed(self):
  d=copy.deepcopy(V361); d["tracks"][0]["points"][0][0]=float("nan")
  with self.assertRaises(ValueError): audit_full_calendar_geometry_v362(V141,d)
 def test_wrong_calendar_fails_closed(self):
  with self.assertRaises(ValueError): audit_full_calendar_geometry_v362(V141,V361,OFFICIAL_GPS_V362[:-1])
if __name__=="__main__": unittest.main(verbosity=2)
