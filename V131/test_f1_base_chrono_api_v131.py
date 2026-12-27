import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen
from unittest.mock import patch

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V131.f1_base_chrono_api_v131 import build_base_chrono_api_payload_v131
import f1_web_service_v111 as service


class V131BaseChronoApiTests(unittest.TestCase):
    def test_default_payload_returns_all_18_base_circuits_without_simulation(self):
        payload = build_base_chrono_api_payload_v131()
        self.assertEqual(payload["api_version"], "V131")
        self.assertEqual(payload["covered_circuit_count"], 18)
        self.assertEqual(payload["missing_circuits"], [])
        self.assertFalse(payload["simulation_started"])
        self.assertEqual(len(payload["results"]), 18)
        self.assertEqual(tuple(row["gp"] for row in payload["results"]), OFFICIAL_GPS)

    def test_gp_filter_returns_all_six_team_car_chronos(self):
        payload = build_base_chrono_api_payload_v131(gp="Monza")
        self.assertEqual(payload["kind"], "all_teams_for_gp")
        self.assertEqual(len(payload["results"]), 6)
        self.assertEqual({row["team"] for row in payload["results"]}, set(OFFICIAL_TEAMS))
        self.assertAlmostEqual(payload["base"]["base_chrono_s"], 78.327)

    def test_team_filter_returns_v120_corrected_chrono(self):
        payload = build_base_chrono_api_payload_v131(gp="Monza", team="Ferrari")
        row = payload["result"]
        self.assertEqual(row["team"], "Ferrari")
        self.assertAlmostEqual(row["chrono_after_car_s"], row["base_chrono_s"] - row["car_gain_s_per_lap"])

    def test_team_filter_returns_all_18_chrono_rows(self):
        payload = build_base_chrono_api_payload_v131(team="Ferrari")
        self.assertEqual(payload["kind"], "selected_team_season")
        self.assertEqual(payload["covered_circuit_count"], 18)
        self.assertEqual(len(payload["results"]), 18)
        self.assertTrue(all(row["team"] == "Ferrari" for row in payload["results"]))

    def test_german_gp_filters_return_anchored_chronos(self):
        for gp, year, lap in (("Hockenheim", 2018, 71.152), ("Nürburgring", 2020, 84.390)):
            payload = build_base_chrono_api_payload_v131(gp=gp)
            self.assertEqual(len(payload["results"]), 6)
            self.assertEqual(payload["base"]["anchor_source_year"], year)
            self.assertAlmostEqual(payload["base"]["base_chrono_s"], lap, places=8)

    def test_http_endpoint_exposes_base_chronos(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), service.F1Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with urlopen(f"http://127.0.0.1:{server.server_port}/api/new-game/base-chrono") as response:
                payload = json.load(response)
            self.assertEqual(payload["api_version"], "V131")
            self.assertEqual(payload["covered_circuit_count"], 18)
            with urlopen(f"http://127.0.0.1:{server.server_port}/api/new-game/base-chrono?team=Ferrari") as response:
                selected = json.load(response)
            self.assertEqual(selected["kind"], "selected_team_season")
            self.assertEqual(len(selected["results"]), 18)
            with urlopen(f"http://127.0.0.1:{server.server_port}/api/new-game/base-chrono?gp=Monza&team=Ferrari") as response:
                single = json.load(response)
            self.assertEqual(single["result"]["team"], "Ferrari")
            with urlopen(f"http://127.0.0.1:{server.server_port}/api/new-game/base-chrono?gp=Hockenheim") as response:
                german = json.load(response)
            self.assertEqual(german["base"]["anchor_source_year"], 2018)
            self.assertAlmostEqual(german["base"]["base_chrono_s"], 71.152, places=8)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
