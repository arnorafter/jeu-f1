import unittest
from math import hypot
from V377.lateral_motion_v377 import LateralMotionRunV377,LateralMotionSampleV377
from V392.conservative_swept_clearance_v392 import audit_conservative_duel_v392,_segment_distance_to_origin_v392
IDS=tuple(f"C{i:02d}" for i in range(18))
def make(a,b):
 d={}
 for i,c in enumerate(IDS):
  pair=a if c=="C00" else b if c=="C01" else ((500+i*20,0),(510+i*20,0))
  d[c]=tuple(LateralMotionSampleV377(t,x,180,y) for t,(x,y) in zip((0.,1.),pair))
 return LateralMotionRunV377(5000.,d)
class V392Tests(unittest.TestCase):
 def audit(self,run):
  return audit_conservative_duel_v392(run,attacker_id="C00",defender_id="C01",
   vehicle_length_m_by_car={c:4. for c in IDS},vehicle_width_m_by_car={c:2. for c in IDS})
 def test_segment_minimum_distance(self):
  self.assertAlmostEqual(_segment_distance_to_origin_v392(5,0,-5,0),0)
  self.assertAlmostEqual(_segment_distance_to_origin_v392(5,4,10,4),hypot(5,4))
 def test_distant_interval_is_certified_clear(self):
  r=self.audit(make(((100,0),(110,0)),((120,0),(130,0))))
  self.assertEqual(r.certified_clear_interval_count,1)
  self.assertEqual(r.unresolved_interval_count,0)
 def test_crossing_interval_remains_unresolved_not_mislabelled_collision(self):
  r=self.audit(make(((100,0),(110,0)),((110,0),(100,0))))
  self.assertEqual(r.certified_clear_interval_count,0)
  self.assertEqual(r.unresolved_interval_count,1)
  self.assertFalse(r.intervals[0].certified_clear)
 def test_large_dimensions_expand_conservative_bound(self):
  run=make(((100,0),(110,0)),((120,0),(130,0)))
  small=self.audit(run)
  large=audit_conservative_duel_v392(run,attacker_id="C00",defender_id="C01",
   vehicle_length_m_by_car={c:20. for c in IDS},vehicle_width_m_by_car={c:10. for c in IDS})
  self.assertGreater(large.unresolved_interval_count,small.unresolved_interval_count)
if __name__=="__main__": unittest.main()
