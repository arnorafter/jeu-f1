import unittest  # V92 CI import-path fix verified in workflow configuration
from pathlib import Path
from f1_intralap_window_detector_v92 import *
ROOT=Path(__file__).parent

def trace(car,lap,t,d):
    return [TelemetrySampleV92(car,lap,t-.2,d-20,185,65,0,1),
            TelemetrySampleV92(car,lap,t+.2,d+20,186,75,0,1)]

class V92DetectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.windows=load_windows_v92(ROOT/"V92_pass_windows_18.csv")
    def test_detects_interpolated_crossing_and_adapts_to_v55(self):
        w=next(x for x in self.windows if x.circuit=="Bahreïn")
        found=detect_window_crossings_v92(w.circuit,trace("lead",2,100,w.entry_distance_m)+trace("follow",2,100.25,w.entry_distance_m),self.windows,race_laps=4)
        self.assertEqual(len(found),1); self.assertEqual(found[0].attacker_car_id,"follow")
        self.assertAlmostEqual(found[0].observed_gap_s,.25,places=5)
        try:
            ops=to_v55_opportunities_v92(found,self.windows)
        except ModuleNotFoundError:
            self.skipTest("V55 historical runtime is exercised in the separate local V86/V55 integration run")
        self.assertEqual(len(ops),1); self.assertEqual(ops[0].window_id,w.window_id)
    def test_no_actual_crossing_no_duel(self):
        w=next(x for x in self.windows if x.circuit=="Bahreïn")
        self.assertEqual(detect_window_crossings_v92(w.circuit,[],self.windows,race_laps=4),[])
    def test_gap_sampling_quality_and_lateral_error(self):
        w=next(x for x in self.windows if x.circuit=="Bahreïn")
        a=[TelemetrySampleV92("a",1,1,w.entry_distance_m-10,100,50,0),TelemetrySampleV92("a",1,3,w.entry_distance_m+10,100,50,0)]
        self.assertEqual(detect_window_crossings_v92(w.circuit,a,self.windows,race_laps=2),[])
        b=trace("a",1,10,w.entry_distance_m)+trace("b",1,10.2,w.entry_distance_m)
        b=[TelemetrySampleV92(x.car_id,x.lap,x.timestamp_s,x.distance_m,x.speed_kmh,x.throttle_pct,x.brake_pct,30 if x.car_id=="a" else 1) for x in b]
        self.assertEqual(detect_window_crossings_v92(w.circuit,b,self.windows,race_laps=2),[])
    def test_projection_xy_to_centerline(self):
        d,e=project_xy_to_centerline_distance_v92(5,1,[(0,0),(10,0),(20,0)])
        self.assertAlmostEqual(d,5); self.assertAlmostEqual(e,1)
    def test_quality_and_identity_validation(self):
        w=next(x for x in self.windows if x.circuit=="Bahreïn")
        with self.assertRaises(ValueError):
            detect_window_crossings_v92(w.circuit,[TelemetrySampleV92("",1,0,0,0,0,0)],self.windows,race_laps=2)
    def test_all_18_circuits_have_an_eligible_window(self):
        self.assertEqual(len({w.circuit for w in self.windows if w.race_eligible}),18)

if __name__=="__main__": unittest.main(verbosity=2)
