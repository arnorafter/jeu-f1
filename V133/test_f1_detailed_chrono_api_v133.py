import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen

from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS
from V133.f1_detailed_chrono_api_v133 import build_detailed_base_chrono_api_payload_v133
import f1_web_service_v111 as service


class V133DetailedChronoApiTests(unittest.TestCase):
    def test_default_payload_returns_16_anchored_circuits_and_1350_portions(self):
        payload = build_detailed_base_chrono_api_payload_v133()
        self.assertEqual(payload["api_version"], "V133")
        self.assertEqual(payload["portion_count"], 1350)
        self.assertEqual(payload["covered_circuit_count"], 16)
        self.assertEqual(set(payload["missing_2024_anchors"]), {"Hockenheim", "Nürburgring"})
        self.assertFalse(payload["simulation_started"])

    def test_team_filter_returns_16_detailed_chronos(self):
        payload = build_detailed_base_chrono_api_payload_v133(team="Ferrari")
        self.assertEqual(payload["kind"], "selected_team_season")
        self.assertEqual(len(payload["results"]), 16)
        self.assertTrue(all(row["team"] == "Ferrari" for row in payload["results"]))

    def test_gp_filter_returns_all_six_teams_and_portion_detail(self):
        payload = build_detailed_base_chrono_api_payload_v133(gp="Monza")
        self.assertEqual(payload["kind"], "all_teams_for_gp")
        self.assertEqual(len(payload["results"]), 6)
        self.assertEqual({row["team"] for row in payload["results"]}, set(OFFICIAL_TEAMS))
        self.assertEqual(payload["base"]["portion_count"], 42)
        self.assertAlmostEqual(payload["base"]["base_chrono_s"], 78.327)

    def test_unknown_team_and_unanchored_gp_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unknown team"):
            build_detailed_base_chrono_api_payload_v133(team="Not a team")
        with self.assertRaisesRegex(ValueError, "No 2024 qualifying anchor"):
            build_detailed_base_chrono_api_payload_v133(gp="Hockenheim")

    def test_http_endpoint_exposes_detailed_chronos_without_simulation(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), service.F1Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with urlopen(f"http://127.0.0.1:{server.server_port}/api/new-game/base-chrono-detailed?team=Ferrari") as response:
                payload = json.load(response)
            self.assertEqual(payload["api_version"], "V133")
            self.assertEqual(payload["portion_count"], 1350)
            self.assertEqual(len(payload["results"]), 16)
            self.assertFalse(payload["simulation_started"])
            with self.assertRaises(HTTPError) as caught:
                urlopen(f"http://127.0.0.1:{server.server_port}/api/new-game/base-chrono-detailed?gp=Hockenheim")
            self.assertEqual(caught.exception.code, 404)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
