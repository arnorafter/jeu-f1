import unittest
from V377.lateral_motion_v377 import LateralMotionRunV377,LateralMotionSampleV377
from V391.adaptive_duel_sweep_v391 import audit_adaptive_duel_v391
IDS=tuple(f"C{i:02d}" for i in range(18))

def make_run(a,b):
    streams={}
    for i,cid in enumerate(IDS):
        pair=a if cid=="C00" else b if cid=="C01" else ((500+i*20,0),(510+i*20,0))
        streams[cid]=tuple(LateralMotionSampleV377(t,x,180,y) for t,(x,y) in zip((0.,2.),pair))
    return LateralMotionRunV377(5000.,streams)

class AdaptiveDuelV391Tests(unittest.TestCase):
    def audit(self,run,width=2.):
        return audit_adaptive_duel_v391(run,attacker_id="C00",defender_id="C01",
            vehicle_length_m_by_car={c:5. for c in IDS},
            vehicle_width_m_by_car={c:width for c in IDS})
    def test_subdivision_scales_with_relative_motion_and_explicit_width(self):
        slow=make_run(((100,-1.2),(101,-1.2)),((100,1.2),(101,1.2)))
        fast=make_run(((100,-1.2),(110,-1.2)),((110,1.2),(100,1.2)))
        a,b=self.audit(slow),self.audit(fast)
        self.assertGreater(b.screened_timestamp_count,a.screened_timestamp_count)
        self.assertLessEqual(b.maximum_relative_step_m,1.0)
    def test_narrower_explicit_width_increases_resolution(self):
        run=make_run(((100,-1.2),(110,-1.2)),((110,1.2),(100,1.2)))
        self.assertGreater(self.audit(run,1.0).screened_timestamp_count,
                           self.audit(run,2.0).screened_timestamp_count)
    def test_detects_crossing_and_preserves_parallel_clear_case(self):
        cross=make_run(((100,-1.2),(110,-1.2)),((110,-1.2),(100,-1.2)))
        parallel=make_run(((100,-1.2),(110,-1.2)),((100,1.2),(110,1.2)))
        self.assertTrue(self.audit(cross).audit.overlaps)
        self.assertFalse(self.audit(parallel).audit.overlaps)
    def test_rejects_nonfinite_speed(self):
        run=make_run(((100,-1.2),(110,-1.2)),((100,1.2),(110,1.2)))
        rows=dict(run.samples_by_car); rows["C00"]=(rows["C00"][0],LateralMotionSampleV377(2.,110,float("nan"),-1.2))
        with self.assertRaisesRegex(ValueError,"finite"):
            self.audit(LateralMotionRunV377(5000.,rows))

if __name__=="__main__": unittest.main()
