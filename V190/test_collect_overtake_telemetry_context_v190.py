import unittest
from V190.collect_overtake_telemetry_context_v190 import correlate, window_for, records_for_pair

class FakeClient:
    def __init__(self): self.calls=[]
    def get(self, endpoint, params):
        self.calls.append((endpoint, params))
        if endpoint == "sessions":
            return [{"session_key": 100, "meeting_key": 1, "session_name": "Race",
                     "circuit_short_name": "Melbourne", "location": "Melbourne", "year": 2024}]
        if endpoint == "overtakes":
            return [
                {"date":"2024-03-24T05:00:00+00:00","overtaking_driver_number":1,
                 "overtaken_driver_number":2,"position":3},
                {"date":"2024-03-24T05:10:00+00:00","overtaking_driver_number":3,
                 "overtaken_driver_number":4,"position":5},
            ]
        if endpoint in ("position", "location", "car_data"):
            return [{"driver_number":1,"date":"2024-03-24T05:00:00+00:00","position":3}]
        return []

class V190Tests(unittest.TestCase):
    def test_capture_window_is_utc_and_symmetric(self):
        start,end=window_for("2024-03-24T05:00:00+00:00")
        self.assertEqual(start,"2024-03-24T04:59:57.000000+00:00")
        self.assertEqual(end,"2024-03-24T05:00:03.000000+00:00")
    def test_pair_partition_does_not_invent_missing_driver_samples(self):
        result=records_for_pair([{"driver_number":1},{"driver_number":3}],(1,2))
        self.assertEqual(len(result["1"]),1)
        self.assertEqual(len(result["2"]),0)
    def test_sampling_is_bounded_and_chronological(self):
        c=FakeClient(); r=correlate(c,2024,1)
        aus=next(x for x in r["circuits"] if x["target"]=="Australia")
        self.assertEqual(aus["feed_candidate_count"],2)
        self.assertEqual(aus["sampled_event_count"],1)
        self.assertEqual(aus["sampled_events"][0]["candidate"]["overtaking_driver_number"],1)
    def test_raw_telemetry_is_never_promoted_to_confirmed_pass(self):
        r=correlate(FakeClient(),2024,2)
        aus=next(x for x in r["circuits"] if x["target"]=="Australia")
        for event in aus["sampled_events"]:
            self.assertEqual(event["on_track_status"],"UNCLASSIFIED_REQUIRES_MANUAL_AND_GEOMETRIC_REVIEW")
    def test_both_driver_ids_are_queried(self):
        c=FakeClient(); correlate(c,2024,1)
        for endpoint in ("position","location","car_data"):
            params=next(p for e,p in c.calls if e==endpoint)
            ids=[v for k,v in params if k=="driver_number"]
            self.assertEqual(ids,[1,2])
    def test_invalid_sample_size_rejected(self):
        with self.assertRaises(ValueError): correlate(FakeClient(),2024,0)

if __name__=="__main__": unittest.main()
