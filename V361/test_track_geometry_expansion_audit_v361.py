import json
import unittest
from pathlib import Path
from track_geometry_expansion_audit_v361 import audit_v361
DATA=json.loads((Path(__file__).with_name("expanded_missing_circuit_centerlines_v361.json")).read_text(encoding="utf-8"))
class TestV361(unittest.TestCase):
 def test_six_expected_gps_are_present(self):
  r=audit_v361(DATA); self.assertEqual(r["track_count"],6); self.assertEqual({t["official_gp"] for t in r["tracks"]},{"Silverstone","Imola","Hockenheim","Nürburgring","Belgique","Bahreïn"})
 def test_imola_widths_unavailable(self):
  t=next(t for t in DATA["tracks"] if t["official_gp"]=="Imola"); self.assertFalse(t["widths_available"]); self.assertIsNone(t["track_widths_m"])
 def test_missing_source_provenance_rejected(self):
  d=json.loads(json.dumps(DATA)); d["tracks"][0]["source_url"]=""; self.assertRaises(ValueError,audit_v361,d)
 def test_duplicate_gp_rejected(self):
  d=json.loads(json.dumps(DATA)); d["tracks"][1]["official_gp"]=d["tracks"][0]["official_gp"]; self.assertRaises(ValueError,audit_v361,d)
 def test_invalid_coordinate_rejected(self):
  d=json.loads(json.dumps(DATA)); d["tracks"][0]["points"][0][0]=float("nan"); self.assertRaises(ValueError,audit_v361,d)
 def test_width_count_mismatch_rejected(self):
  d=json.loads(json.dumps(DATA)); d["tracks"][0]["track_widths_m"].pop(); self.assertRaises(ValueError,audit_v361,d)
if __name__=="__main__": unittest.main()
