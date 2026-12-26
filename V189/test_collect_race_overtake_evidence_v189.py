import unittest
from V189.collect_race_overtake_evidence_v189 import match_circuit, collect

class FakeClient:
    def __init__(self): self.calls=[]
    def get(self,endpoint,params):
        self.calls.append((endpoint,params))
        if endpoint=="sessions":
            return [{"session_key":100,"meeting_key":1,"session_name":"Race","circuit_short_name":"Melbourne","location":"Melbourne","year":2024,"is_cancelled":False},
                    {"session_key":101,"meeting_key":2,"session_name":"Race","circuit_short_name":"Miami","location":"Miami","year":2024,"is_cancelled":False}]
        if endpoint=="overtakes":
            return [{"date":"2024-03-24T05:00:00+00:00","overtaking_driver_number":1,"overtaken_driver_number":2,"position":3}]
        return []

class V189Tests(unittest.TestCase):
    def test_circuit_matching(self):
        self.assertEqual(match_circuit({"circuit_short_name":"Melbourne","location":"Melbourne"}),"Australia")
        self.assertEqual(match_circuit({"circuit_short_name":"Austin","location":"Austin"}),"United States Austin")
        self.assertIsNone(match_circuit({"circuit_short_name":"Miami","location":"Miami"}))
    def test_missing_tracks_explicit(self):
        r=collect(FakeClient(),2024)
        self.assertEqual(r["matched_race_sessions"],1)
        self.assertIn("Germany Hockenheim",r["missing_targets"])
        self.assertIn("Germany Nürburgring",r["missing_targets"])
    def test_events_not_promoted(self):
        r=collect(FakeClient(),2024); aus=next(x for x in r["circuits"] if x["target"]=="Australia")
        self.assertEqual(aus["overtake_candidates"][0]["on_track_status"],"UNCLASSIFIED_REQUIRES_TELEMETRY_AND_CONTEXT")
        self.assertEqual(r["promotion_policy"],"NO_EVENT_IS_EMPIRICALLY_VALIDATED_BY_THIS_INVENTORY_ALONE")
    def test_context_endpoints_collected(self):
        c=FakeClient(); collect(c,2024)
        self.assertIn(("pit",{"session_key":100}),c.calls)
        self.assertIn(("race_control",{"session_key":100}),c.calls)
    def test_duplicate_session_rejected(self):
        class Duplicate(FakeClient):
            def get(self,endpoint,params):
                if endpoint=="sessions": return [{"session_key":1,"circuit_short_name":"Melbourne","location":"Melbourne"},{"session_key":2,"circuit_short_name":"Melbourne","location":"Melbourne"}]
                return []
        with self.assertRaises(ValueError): collect(Duplicate(),2024)
if __name__=="__main__": unittest.main()
