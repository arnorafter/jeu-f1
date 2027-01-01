"""V424 — official FIA Imola map anchors, kept relative until georeferenced."""
import json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"V424"/"imola_fia_2025_reference_anchors_v424.json"
class V424FiaImolaAnchorsTests(unittest.TestCase):
 def test_official_layout_identity(self):
  p=json.loads(DATA.read_text(encoding="utf-8"))
  self.assertEqual(p["official"]["centreline_length_m"],4909)
  self.assertEqual(p["official"]["numbered_corners"],19)
  self.assertEqual(len(p["localization"]["corner_stations_m"]),19)
 def test_official_relative_landmarks_are_preserved(self):
  p=json.loads(DATA.read_text(encoding="utf-8"))
  anchors={x["name"]:x for x in p["lap_reference"]["sector_markers"]+p["lap_reference"]["other_markers"]}
  self.assertEqual(anchors["S1"]["distance_to_corner_m"],115)
  self.assertEqual(anchors["S2"]["distance_to_corner_m"],190)
  self.assertEqual(anchors["Speed Trap"]["distance_to_corner_m"],120)
  self.assertEqual(anchors["DRS Detection 1"]["distance_to_corner_m"],385)
  self.assertEqual(anchors["DRS Activation 1"]["distance_to_corner_m"],40)
 def test_no_unverified_absolute_stations_are_fabricated(self):
  p=json.loads(DATA.read_text(encoding="utf-8"))
  self.assertTrue(all(x["station_m"] is None for x in p["localization"]["corner_stations_m"]))
  self.assertEqual(p["localization"]["status"],"OFFICIAL_ORDER_AND_RELATIVE_MARKERS_ONLY")
if __name__=="__main__": unittest.main(verbosity=2)
