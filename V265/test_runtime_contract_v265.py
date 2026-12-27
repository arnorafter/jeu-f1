from __future__ import annotations

import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from V111 import f1_web_service_v111 as service
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS


class SeasonSeedRuntimeContractV265Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), service.F1Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def post_seeds(self, payload):
        request = Request(
            self.base + "/api/new-game/seeds",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urlopen(request) as response:
            return json.load(response)

    def test_api_generates_18_stable_seeds_and_preserves_explicit_values(self):
        explicit = {OFFICIAL_GPS[0]: 123456}
        payload = {"schema_version": 1, "season_identity": "Saison 2027", "existing_seeds": explicit}
        first = self.post_seeds(payload)
        second = self.post_seeds(payload)
        self.assertEqual(first, second)
        self.assertEqual(first["seed_version"], "V265")
        self.assertEqual(first["grand_prix_count"], 18)
        self.assertEqual(len(first["seeds"]), 18)
        self.assertEqual(first["seeds"][0]["seed"], 123456)
        self.assertEqual(first["seeds"][0]["source"], "explicit_preserved")
        self.assertTrue(all(row["source"] == "deterministic_generated" for row in first["seeds"][1:]))
        self.assertFalse(first["simulation_started"])
        self.assertFalse(first["sporting_rules_changed"])

    def test_api_rejects_invalid_schema_and_invalid_seed_without_starting_simulation(self):
        for payload in (
            {"schema_version": 2, "season_identity": "Saison 2027"},
            {"schema_version": 1, "season_identity": "   "},
            {"schema_version": 1, "season_identity": "Saison 2027", "existing_seeds": {OFFICIAL_GPS[0]: True}},
        ):
            with self.subTest(payload=payload), self.assertRaises(HTTPError) as caught:
                self.post_seeds(payload)
            self.assertEqual(caught.exception.code, 400)


if __name__ == "__main__":
    unittest.main(verbosity=2)
