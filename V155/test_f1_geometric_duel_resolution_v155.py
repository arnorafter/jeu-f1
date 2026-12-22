import unittest
from f1_intralap_window_detector_v92 import TelemetrySampleV92
from f1_geometric_duel_resolution_v155 import DriverDuelContextV155,PassingWindowGeometryV155,resolve_geometric_duels_v155

def trace(car,lap,entry_t,exit_t):
    return [TelemetrySampleV92(car,lap,entry_t-.2,80,180,70,0,1),
            TelemetrySampleV92(car,lap,entry_t+.2,120,185,80,0,1),
            TelemetrySampleV92(car,lap,exit_t-.2,280,190,90,0,1),
            TelemetrySampleV92(car,lap,exit_t+.2,320,195,95,0,1)]
def contexts(ids): return {c:DriverDuelContextV155(c,80,75) for c in ids}

class GeometricDuelResolutionV155Tests(unittest.TestCase):
    def setUp(self): self.window=PassingWindowGeometryV155("TEST_E1",100,300,.8)
    def run_rows(self,rows,ids,**kw):
        return resolve_geometric_duels_v155("Test",rows,[self.window],contexts(ids),race_laps=1,**kw)
    def test_completed_overtake_requires_exit_order_reversal(self):
        r=self.run_rows(trace("lead",1,10,20)+trace("follow",1,10.3,19.7),["lead","follow"])
        self.assertEqual(len(r),1); self.assertEqual(r[0].outcome,"PASS_COMPLETED")
        self.assertEqual(r[0].attacker_car_id,"follow"); self.assertGreater(r[0].exit_order_gap_s,0)
    def test_no_exit_reversal_is_defended_not_a_pass(self):
        r=self.run_rows(trace("lead",1,10,20)+trace("follow",1,10.3,20.4),["lead","follow"])
        self.assertEqual(r[0].outcome,"DEFENDED")
    def test_gap_outside_window_limit_produces_no_duel(self):
        self.assertEqual(self.run_rows(trace("lead",1,10,20)+trace("follow",1,11,19.7),["lead","follow"]),[])
    def test_incomplete_exit_telemetry_cannot_claim_overtake(self):
        rows=trace("lead",1,10,20)+[TelemetrySampleV92("follow",1,10.1,80,180,70,0,1),TelemetrySampleV92("follow",1,10.5,120,185,80,0,1)]
        self.assertEqual(self.run_rows(rows,["lead","follow"]),[])
    def test_rating_margin_is_context_only_and_source_is_explicit(self):
        rows=trace("lead",1,10,20)+trace("follow",1,10.3,19.7); ctx=contexts(["lead","follow"])
        ctx["follow"]=DriverDuelContextV155("follow",62,70)
        r=resolve_geometric_duels_v155("Test",rows,[self.window],ctx,race_laps=1,source="REAL_SYNCHRONIZED_TELEMETRY")
        self.assertEqual(r[0].outcome,"PASS_COMPLETED"); self.assertEqual(r[0].rating_margin,-13)
        self.assertTrue(r[0].evidence.startswith("REAL_SYNCHRONIZED_TELEMETRY"))
    def test_eighteen_car_grid_limits_each_car_to_one_duel_per_lap(self):
        ids=[f"CAR-{i:02d}" for i in range(1,19)]; rows=[]
        for i,c in enumerate(ids): rows+=trace(c,1,10+i*.04,20+i*.04)
        r=self.run_rows(rows,ids)
        self.assertLessEqual(len(r),9)
        involved=[x for item in r for x in (item.attacker_car_id,item.defender_car_id)]
        self.assertEqual(len(involved),len(set(involved)))
    def test_bad_lateral_projection_at_exit_rejects_duel(self):
        rows=trace("lead",1,10,20)+trace("follow",1,10.3,19.7)
        rows=[TelemetrySampleV92(x.car_id,x.lap,x.timestamp_s,x.distance_m,x.speed_kmh,x.throttle_pct,x.brake_pct,
                                 20 if x.car_id=="follow" and x.distance_m>250 else x.lateral_error_m) for x in rows]
        self.assertEqual(self.run_rows(rows,["lead","follow"]),[])
    def test_low_speed_crossing_is_rejected(self):
        rows=trace("lead",1,10,20)+trace("follow",1,10.3,19.7)
        rows=[TelemetrySampleV92(x.car_id,x.lap,x.timestamp_s,x.distance_m,
                                 5 if x.car_id=="follow" and x.distance_m>250 else x.speed_kmh,
                                 x.throttle_pct,x.brake_pct,x.lateral_error_m) for x in rows]
        self.assertEqual(self.run_rows(rows,["lead","follow"]),[])
    def test_invalid_window_and_unknown_source_are_rejected(self):
        with self.assertRaises(ValueError): PassingWindowGeometryV155("bad",200,100,.5).validate()
        with self.assertRaises(ValueError): resolve_geometric_duels_v155("Test",[],[self.window],{},race_laps=1,source="GPS-ish")

if __name__=="__main__": unittest.main()
