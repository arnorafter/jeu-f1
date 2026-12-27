from __future__ import annotations

import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from V111 import f1_web_service_v111 as service
from V114.f1_new_game_setup_v114 import load_official_roster_v114


class QualifyingLedgerRuntimeContractV286Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), service.F1Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
        cls.roster = load_official_roster_v114()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def post_attempts(self, payload):
        request = Request(
            self.base + "/api/new-game/qualifying/attempts",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urlopen(request) as response:
            return json.load(response)

    def test_api_uses_official_18_driver_roster_and_keeps_missing_attempts_unranked(self):
        driver = self.roster[0]["driver"]
        result = self.post_attempts({
            "schema_version": 1,
            "session": "Q1",
            "attempts": [{
                "attempt_id": "q1-observed-001",
                "driver_id": driver,
                "lap_time_s": 80.0,
                "sector_times_s": [20.0, 40.0, 20.0],
            }],
        })
        self.assertEqual(result["version"], "V286")
        self.assertEqual(result["roster_source"], "official_V53_roster")
        self.assertEqual(result["classified_driver_count"], 1)
        self.assertEqual(result["unclassified_driver_count"], 17)
        self.assertEqual(result["drivers"][0]["driver_id"], driver)
        self.assertEqual(sum(row["lap_time_s"] is None for row in result["drivers"]), 17)

    def test_api_accepts_q2_as_the_second_and_final_qualifying_session(self):
        driver = self.roster[1]["driver"]
        result = self.post_attempts({
            "schema_version": 1,
            "session": "Q2",
            "attempts": [{
                "attempt_id": "q2-observed-001",
                "driver_id": driver,
                "lap_time_s": 81.0,
                "sector_times_s": [20.0, 40.0, 21.0],
            }],
        })
        self.assertEqual(result["session"], "Q2")
        self.assertEqual(result["classified_driver_count"], 1)
        self.assertEqual(result["unclassified_driver_count"], 17)
        self.assertFalse(result["elimination_rules_applied"])
        self.assertFalse(result["missing_attempts_invented"])

    def test_api_rejects_unknown_driver_without_fabricating_a_classification(self):
        with self.assertRaises(HTTPError) as caught:
            self.post_attempts({
                "schema_version": 1,
                "session": "Q1",
                "attempts": [{
                    "attempt_id": "unknown-driver",
                    "driver_id": "not-in-official-roster",
                    "lap_time_s": 80.0,
                    "sector_times_s": [20.0, 40.0, 20.0],
                }],
            })
        self.assertEqual(caught.exception.code, 400)

    def test_api_rejects_unsupported_sessions_and_free_practice_sessions(self):
        for session in ("QX", "EL1", "EL2", "EL3", "Q4"):
            with self.subTest(session=session), self.assertRaises(HTTPError) as caught:
                self.post_attempts({
                    "schema_version": 1,
                    "session": session,
                    "attempts": [],
                })
            self.assertEqual(caught.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
