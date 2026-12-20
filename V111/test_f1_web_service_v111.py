import json
import os
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.request import urlopen
from urllib.error import HTTPError

import f1_web_service_v111 as service


def dashboard():
    rows = [{"position": i, "driver": f"Driver {i}", "team": f"Team {(i-1)//3+1}", "elapsed_s": 100.0 + i} for i in range(1, 19)]
    return {
        "schema_version": 1,
        "completed_grands_prix": 1,
        "grand_prix_order": ["Abu Dhabi"],
        "rounds": [{"grand_prix": "Abu Dhabi", "classification": rows, "safety_car_laps": [], "safety_car_transitions": []}],
        "driver_championship": [{"driver": f"Driver {i}", "team": f"Team {(i-1)//3+1}"} for i in range(1, 19)],
        "team_championship": [{"team": f"Team {i}"} for i in range(1, 7)],
        "points_totals": {"drivers": 26, "teams": 26},
    }


class V111WebServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.file = Path(self.temp.name) / "season.json"
        self.patch = patch.object(service, "SEASON_FILE", self.file)
        self.patch.start()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), service.F1Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.patch.stop()
        self.temp.cleanup()

    def test_health_endpoint(self):
        with urlopen(self.base + "/api/health") as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(json.load(response)["status"], "ok")

    def test_missing_season_is_not_replaced_by_fake_data(self):
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.base + "/api/season")
        self.assertEqual(caught.exception.code, 404)
        self.assertEqual(json.loads(caught.exception.read())["error"], "no_season")

    def test_published_valid_dashboard_is_served(self):
        expected = dashboard()
        self.file.write_text(json.dumps(expected), encoding="utf-8")
        with urlopen(self.base + "/api/season") as response:
            self.assertEqual(json.load(response), expected)

    def test_invalid_dashboard_is_not_served(self):
        self.file.write_text(json.dumps({"schema_version": 1, "rounds": []}), encoding="utf-8")
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.base + "/api/season")
        self.assertEqual(caught.exception.code, 503)

    def test_non_finite_points_are_rejected(self):
        invalid = dashboard()
        invalid["points_totals"] = {"drivers": float("inf"), "teams": float("inf")}
        with self.assertRaisesRegex(ValueError, "Non-finite points totals"):
            service.validate_dashboard(invalid)

    def test_malformed_classification_rows_are_rejected(self):
        invalid = dashboard()
        invalid["rounds"][0]["classification"] = ["not a row"] * 18
        with self.assertRaisesRegex(ValueError, "malformed classification row"):
            service.validate_dashboard(invalid)

    def test_non_finite_elapsed_times_are_rejected(self):
        invalid = dashboard()
        invalid["rounds"][0]["classification"][0]["elapsed_s"] = float("nan")
        with self.assertRaisesRegex(ValueError, "non-finite elapsed time"):
            service.validate_dashboard(invalid)

    def test_new_game_route_serves_configuration_screen(self):
        with urlopen(self.base + "/new-game") as response:
            html = response.read().decode("utf-8")
            self.assertEqual(response.status, 200)
            self.assertIn("F1 Manager — Nouvelle partie", html)
            self.assertIn("Enregistrer ma configuration", html)
            self.assertIn("Benetton", html)

    def test_root_serves_existing_mobile_interface(self):
        with urlopen(self.base + "/") as response:
            html = response.read().decode("utf-8")
        self.assertIn("F1 Manager", html)
        self.assertIn('name="viewport"', html)


if __name__ == "__main__":
    unittest.main()
