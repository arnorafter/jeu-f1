import unittest
from types import SimpleNamespace

import requests

from V192.collect_full_lap_overtake_telemetry_v192 import (
    collect_full_lap_evidence, select_lap_for_event,
)

EVENT = "2024-06-09T18:03:29.688000+00:00"


class FakeClient:
    def __init__(self):
        self.calls = []

    def get(self, endpoint, params):
        self.calls.append((endpoint, params))
        if endpoint == "laps":
            return [
                {"driver_number": 14, "lap_number": 5, "date_start": "2024-06-09T18:02:00+00:00",
                 "lap_duration": 90.0, "is_pit_out_lap": False},
                {"driver_number": 3, "lap_number": 5, "date_start": "2024-06-09T18:02:00+00:00",
                 "lap_duration": 90.0, "is_pit_out_lap": False},
            ]
        if endpoint == "location":
            return [{"date": f"2024-06-09T18:02:{i:02d}+00:00", "x": i, "y": i*2, "z": 0,
                     "driver_number": params["driver_number"]} for i in range(25)]
        if endpoint == "position":
            return [{"date": f"2024-06-09T18:02:{i:02d}+00:00", "position": 5,
                     "driver_number": params["driver_number"]} for i in range(3)]
        raise AssertionError(endpoint)


class V192FullLapEvidenceTests(unittest.TestCase):
    def test_select_lap_requires_event_to_match_measured_lap_interval(self):
        laps = [
            {"driver_number": 14, "lap_number": 4, "date_start": "2024-06-09T18:00:00+00:00",
             "lap_duration": 90.0},
            {"driver_number": 14, "lap_number": 5, "date_start": "2024-06-09T18:02:00+00:00",
             "lap_duration": 90.0},
        ]
        selected = select_lap_for_event(laps, 14, EVENT)
        self.assertEqual(selected["lap_number"], 5)
        self.assertTrue(selected["event_inside_lap_interval"])

    def test_select_lap_does_not_guess_when_no_interval_matches(self):
        laps = [{"driver_number": 14, "lap_number": 5, "date_start": "2024-06-09T18:00:00+00:00",
                 "lap_duration": 60.0}]
        self.assertIsNone(select_lap_for_event(laps, 14, EVENT))

    def test_collects_raw_full_lap_location_and_position_for_both_drivers(self):
        client = FakeClient()
        source = {
            "schema": "V190_OVERTAKE_TELEMETRY_CORRELATION_V1",
            "year": 2024,
            "sampled_candidate_count": 1,
            "circuits": [{
                "target": "Canada", "status": "SAMPLED",
                "session": {"session_key": 9531, "meeting_key": 1237},
                "sampled_events": [{
                    "candidate": {
                        "date": EVENT, "overtaking_driver_number": 14,
                        "overtaken_driver_number": 3, "position": 5,
                    }
                }],
            }],
        }
        result = collect_full_lap_evidence(client, source)
        event = result["circuits"][0]["events"][0]
        self.assertEqual(event["status"], "FULL_LAP_SAMPLES_COLLECTED")
        self.assertEqual(event["driver_laps"]["14"]["lap_number"], 5)
        self.assertEqual(len(event["location_samples_by_driver"]["14"]), 25)
        self.assertEqual(len(event["position_samples_by_driver"]["3"]), 3)
        lap_requests = [params for endpoint, params in client.calls if endpoint == "laps"]
        self.assertEqual({params["driver_number"] for params in lap_requests}, {14, 3})
        self.assertFalse(event["quality"]["location_interpolated"])
        self.assertEqual(result["status_counts"]["FULL_LAP_SAMPLES_COLLECTED"], 1)

    def test_missing_lap_match_is_not_replaced_with_nearest_unrelated_lap(self):
        class MissingLapClient(FakeClient):
            def get(self, endpoint, params):
                if endpoint == "laps":
                    return []
                raise AssertionError("No telemetry request should follow a missing lap match")
        source = {
            "schema": "V190", "year": 2024, "sampled_candidate_count": 1,
            "circuits": [{
                "target": "Canada", "status": "SAMPLED", "session": {"session_key": 9531},
                "sampled_events": [{
                    "candidate": {"date": EVENT, "overtaking_driver_number": 14,
                                  "overtaken_driver_number": 3}
                }],
            }],
        }
        result = collect_full_lap_evidence(MissingLapClient(), source)
        self.assertEqual(result["circuits"][0]["events"][0]["status"],
                         "NO_LAP_MATCH_FOR_EVENT_TIMESTAMP")

    def test_openf1_404_for_filtered_driver_laps_is_recorded_as_missing(self):
        class NotFoundLapClient(FakeClient):
            def get(self, endpoint, params):
                if endpoint == "laps":
                    response = SimpleNamespace(status_code=404)
                    raise requests.HTTPError("404 Client Error", response=response)
                raise AssertionError("No telemetry request should follow missing laps")
        source = {
            "schema": "V190", "year": 2024, "sampled_candidate_count": 1,
            "circuits": [{
                "target": "Canada", "status": "SAMPLED", "session": {"session_key": 9636},
                "sampled_events": [{"candidate": {
                    "date": EVENT, "overtaking_driver_number": 23,
                    "overtaken_driver_number": 3,
                }}],
            }],
        }
        result = collect_full_lap_evidence(NotFoundLapClient(), source)
        event = result["circuits"][0]["events"][0]
        self.assertEqual(event["status"], "NO_LAP_MATCH_FOR_EVENT_TIMESTAMP")
        self.assertEqual(event["missing_driver_numbers"], [23, 3])

    def test_non_404_http_error_is_not_silently_suppressed(self):
        class RateLimitedLapClient(FakeClient):
            def get(self, endpoint, params):
                if endpoint == "laps":
                    response = SimpleNamespace(status_code=429)
                    raise requests.HTTPError("429 Too Many Requests", response=response)
                raise AssertionError(endpoint)
        source = {
            "schema": "V190", "year": 2024, "sampled_candidate_count": 1,
            "circuits": [{"target": "Canada", "status": "SAMPLED",
                "session": {"session_key": 9636}, "sampled_events": [{"candidate": {
                    "date": EVENT, "overtaking_driver_number": 23,
                    "overtaken_driver_number": 3,
                }}]}],
        }
        with self.assertRaises(requests.HTTPError):
            collect_full_lap_evidence(RateLimitedLapClient(), source)

    def test_unavailable_circuit_remains_explicit(self):
        result = collect_full_lap_evidence(FakeClient(), {
            "schema": "V190", "year": 2024, "sampled_candidate_count": 0,
            "circuits": [{"target": "Germany Hockenheim", "status": "NO_RACE_SESSION_IN_SOURCE"}],
        })
        self.assertEqual(result["circuits"][0]["status"], "NO_RACE_SESSION_IN_V190_SOURCE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
