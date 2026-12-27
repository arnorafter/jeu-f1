import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from V265.f1_season_seeds_v265 import build_round_seeds_v265
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V111 import f1_web_service_v111 as service


class V265SeasonSeedsTests(unittest.TestCase):
    def test_generates_eighteen_deterministic_distinct_seeds(self):
        first = build_round_seeds_v265("Saison 2027")
        second = build_round_seeds_v265("Saison 2027")
        self.assertEqual(first, second)
        self.assertEqual(first["grand_prix_count"], 18)
        self.assertEqual(len(first["rounds"]), 18)
        seeds = [row["seed"] for row in first["rounds"]]
        self.assertEqual(len(set(seeds)), 18)
        self.assertEqual([row["gp"] for row in first["rounds"]], list(OFFICIAL_GPS))
        self.assertFalse(first["simulation_started"])

    def test_different_seasons_have_different_generated_seeds(self):
        a = build_round_seeds_v265("Saison 2027")
        b = build_round_seeds_v265("Saison 2028")
        self.assertNotEqual([x["seed"] for x in a["rounds"]], [x["seed"] for x in b["rounds"]])

    def test_explicit_seeds_are_preserved_and_only_missing_values_generated(self):
        supplied = {OFFICIAL_GPS[0]: 123456789, OFFICIAL_GPS[4]: -42}
        result = build_round_seeds_v265("Saison test", supplied)
        by_gp = {row["gp"]: row for row in result["rounds"]}
        self.assertEqual(by_gp[OFFICIAL_GPS[0]], {"gp": OFFICIAL_GPS[0], "seed": 123456789, "seed_origin": "caller_supplied"})
        self.assertEqual(by_gp[OFFICIAL_GPS[4]]["seed"], -42)
        self.assertEqual(result["preserved_count"], 2)
        self.assertEqual(result["generated_count"], 16)

    def test_rejects_invalid_season_and_unknown_gp(self):
        for value in ("", " " , None, "x" * 61):
            with self.subTest(value=value), self.assertRaises(ValueError):
                build_round_seeds_v265(value)
        with self.assertRaisesRegex(ValueError, "Unknown Grand Prix"):
            build_round_seeds_v265("Saison", {"Monaco": 1})
        with self.assertRaises(ValueError):
            build_round_seeds_v265("Saison", {OFFICIAL_GPS[0]: True})

    def test_http_endpoint_returns_seeds_without_starting_simulation(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), service.F1Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            body = json.dumps({"schema_version": 1, "season_name": "Saison 2027",
                               "supplied_seeds": {OFFICIAL_GPS[0]: 77}}).encode()
            request = Request(f"http://127.0.0.1:{server.server_port}/api/new-game/seeds",
                              data=body, headers={"Content-Type": "application/json"}, method="POST")
            with urlopen(request) as response:
                result = json.load(response)
            self.assertEqual(result["grand_prix_count"], 18)
            self.assertEqual(result["rounds"][0]["seed"], 77)
            self.assertEqual(result["rounds"][0]["seed_origin"], "caller_supplied")
            self.assertFalse(result["simulation_started"])
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_new_game_screen_exposes_seed_generation_control(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), service.F1Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with urlopen(f"http://127.0.0.1:{server.server_port}/new-game") as response:
                html = response.read().decode("utf-8")
            self.assertIn('id="v265SeedPanel"', html)
            self.assertIn('id="generateSeasonSeeds"', html)
            self.assertIn('./api/new-game/seeds', html)
            self.assertIn('id="seasonName"', html)
            self.assertIn("roundSeeds:generatedRoundSeeds", html)
            self.assertIn("saved.roundSeeds", html)
            self.assertIn("fetchSeasonSeeds(seasonName)", html)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_http_endpoint_rejects_invalid_payload(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), service.F1Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            request = Request(f"http://127.0.0.1:{server.server_port}/api/new-game/seeds",
                              data=b'{"schema_version":1,"season_name":""}',
                              headers={"Content-Type": "application/json"}, method="POST")
            with self.assertRaises(HTTPError) as caught:
                urlopen(request)
            self.assertEqual(caught.exception.code, 400)
            self.assertEqual(json.loads(caught.exception.read())["error"], "invalid_new_game_input")
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
