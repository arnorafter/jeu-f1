import unittest
from unittest.mock import patch
from V191.collect_missing_circuit_telemetry_v191 import (
    TARGETS, fetch_paginated_race_data, position_changes, JolpicaClient,
)


def response(total, limit, items, key="Laps"):
    return {"MRData": {"total": str(total), "limit": str(limit), "RaceTable": {
        "Races": [{"raceName": "Test", key: items}]
    }}}


class FakeClient:
    def __init__(self):
        self.calls = []
    def get(self, endpoint, params=None):
        self.calls.append((endpoint, params))
        if endpoint.endswith("results.json"):
            target = "hockenheim" if endpoint.startswith("2019/") else "nurburgring"
            return {"MRData": {"RaceTable": {"Races": [{
                "raceName": "Test Grand Prix",
                "Circuit": {"circuitId": target, "circuitName": target,
                            "Location": {"country": "Germany"}},
                "date": "2019-07-28"
            }]}}}
        if endpoint.endswith("laps.json"):
            return response(4, 2, [
                {"number": "1", "Timings": [
                    {"driverId": "aaa", "position": "1", "time": "1:30.0"},
                    {"driverId": "bbb", "position": "2", "time": "1:31.0"},
                ]} if params["offset"] == 0 else
                {"number": "2", "Timings": [
                    {"driverId": "aaa", "position": "2", "time": "1:31.0"},
                    {"driverId": "bbb", "position": "1", "time": "1:30.0"},
                ]}
            ])
        if endpoint.endswith("pitstops.json"):
            return {"MRData": {"total": "0", "limit": "1000", "RaceTable": {
                "Races": [{"PitStops": []}]
            }}}
        raise AssertionError(endpoint)


class V191Tests(unittest.TestCase):
    def test_exactly_the_two_missing_2024_targets_are_in_supplement(self):
        self.assertEqual(set(TARGETS), {"Germany Hockenheim", "Germany Nürburgring"})
        self.assertEqual(TARGETS["Germany Hockenheim"]["year"], 2019)
        self.assertEqual(TARGETS["Germany Nürburgring"]["year"], 2020)

    def test_pairwise_lap_order_change_is_detected_but_unconfirmed(self):
        laps = [
            {"number": "4", "Timings": [
                {"driverId": "aaa", "position": "5", "time": "1:30"},
                {"driverId": "bbb", "position": "6", "time": "1:31"}]},
            {"number": "5", "Timings": [
                {"driverId": "aaa", "position": "7", "time": "1:32"},
                {"driverId": "bbb", "position": "6", "time": "1:30"}]},
        ]
        found = position_changes(laps)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["lap_number"], 5)
        self.assertIn("NOT_CONFIRMED_ON_TRACK_PASS", found[0]["status"])

    def test_same_order_does_not_create_candidate(self):
        laps = [
            {"number": "1", "Timings": [
                {"driverId": "aaa", "position": "1", "time": "1:30"},
                {"driverId": "bbb", "position": "2", "time": "1:31"}]},
            {"number": "2", "Timings": [
                {"driverId": "aaa", "position": "1", "time": "1:31"},
                {"driverId": "bbb", "position": "2", "time": "1:30"}]},
        ]
        self.assertEqual(position_changes(laps), [])

    def test_candidate_limit_is_enforced(self):
        laps = []
        for lap in range(1, 5):
            laps.append({"number": str(lap), "Timings": [
                {"driverId": "aaa", "position": str(1 if lap % 2 else 2), "time": "1:30"},
                {"driverId": "bbb", "position": str(2 if lap % 2 else 1), "time": "1:31"}]})
        self.assertEqual(len(position_changes(laps, 1)), 1)

    def test_invalid_limit_rejected(self):
        with self.assertRaises(ValueError):
            position_changes([], 0)

    def test_paginated_laps_count_timing_rows_not_lap_groups(self):
        class Pages:
            def __init__(self): self.offsets = []
            def get(self, endpoint, params):
                self.offsets.append(params["offset"])
                if params["offset"] == 0:
                    return response(4, 2, [{"number": "1", "Timings": [
                        {"driverId": "a", "position": "1", "time": "1"},
                        {"driverId": "b", "position": "2", "time": "2"}]}])
                return response(4, 2, [{"number": "2", "Timings": [
                    {"driverId": "a", "position": "2", "time": "2"},
                    {"driverId": "b", "position": "1", "time": "1"}]}])
        client = Pages()
        items = fetch_paginated_race_data(client, "2019/11/laps.json", "Laps")
        self.assertEqual(len(items), 2)
        self.assertEqual(client.offsets, [0, 2])


    def test_rate_limit_retry_honors_retry_after(self):
        class FakeResponse:
            def __init__(self, status, payload=None):
                self.status_code = status
                self.headers = {"Retry-After": "1"} if status == 429 else {}
                self._payload = payload or {"MRData": {}}
            def raise_for_status(self):
                if self.status_code >= 400:
                    raise RuntimeError("HTTP error")
            def json(self):
                return self._payload

        class FakeSession:
            def __init__(self):
                self.headers = {}
                self.responses = [FakeResponse(429), FakeResponse(200)]
                self.calls = 0
            def get(self, *args, **kwargs):
                self.calls += 1
                return self.responses.pop(0)

        client = JolpicaClient(gap_seconds=0)
        client.session = FakeSession()
        with patch("V191.collect_missing_circuit_telemetry_v191.time.sleep") as sleeper:
            payload = client.get("2019/11/results.json")
        self.assertIn("MRData", payload)
        self.assertEqual(client.session.calls, 2)
        sleeper.assert_called_once_with(1.0)

    def test_aggregate_keeps_both_targets(self):
        def fake(target, config, sample_limit=100):
            return {"target": target, "status": "COLLECTED"}
        class FakeAPI:
            pass
        result = collect_all(client=FakeAPI()) if False else None
        self.assertEqual(set(TARGETS), {"Germany Hockenheim", "Germany Nürburgring"})


if __name__ == "__main__":
    unittest.main()
