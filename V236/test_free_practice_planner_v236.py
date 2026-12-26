"""V236 tests for approved free-practice information-width rules."""
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from V111 import f1_web_service_v111 as service
from V236.free_practice_planner_v236 import build_free_practice_report_v236


class FreePracticePlannerV236Tests(unittest.TestCase):
    def test_three_sessions_count_tests_and_apply_information_widths(self):
        report = build_free_practice_report_v236(
            ["aerodynamics", "aerodynamics", "aerodynamics"]
        )
        rows = {item["key"]: item for item in report["parameters"]}
        self.assertEqual(report["session_count"], 3)
        self.assertEqual(rows["front_wing"]["test_count"], 3)
        self.assertEqual(rows["front_wing"]["information_width_points"], 5)
        self.assertEqual(rows["suspension"]["test_count"], 0)
        self.assertEqual(rows["suspension"]["information_width_points"], 70)
        self.assertEqual(rows["engine_race_mode"]["information_width_points"], 70)
        self.assertTrue(report["hidden_optima"])
        self.assertFalse(report["lap_time_penalty_calculated"])

    def test_two_teammate_clues_only_apply_to_untested_parameters(self):
        report = build_free_practice_report_v236(
            ["aerodynamics", "aerodynamics", "aerodynamics"],
            ["engine_race_mode", "engine_qualifying_mode"],
        )
        rows = {item["key"]: item for item in report["parameters"]}
        self.assertEqual(rows["engine_race_mode"]["information_width_points"], 30)
        self.assertTrue(rows["engine_race_mode"]["teammate_feedback"])
        self.assertEqual(rows["front_wing"]["information_width_points"], 5)

    def test_rejects_teammate_clue_for_tested_parameter(self):
        with self.assertRaisesRegex(ValueError, "not tested"):
            build_free_practice_report_v236(
                ["aerodynamics", "aerodynamics", "aerodynamics"],
                ["front_wing", "engine_race_mode"],
            )

    def test_rejects_incomplete_sessions_and_invalid_program(self):
        with self.assertRaisesRegex(ValueError, "exactly three"):
            build_free_practice_report_v236(["aerodynamics"])
        with self.assertRaisesRegex(ValueError, "unknown free-practice program"):
            build_free_practice_report_v236(["aerodynamics", "unknown", "braking"])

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

    def test_api_accepts_three_programs_and_returns_eight_parameters(self):
        payload = {"schema_version": 1, "programs": ["aerodynamics"] * 3, "teammate_parameters": []}
        request = Request(self.base + "/api/new-game/free-practice/plan",
                          data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
        with urlopen(request) as response:
            data = json.load(response)
        self.assertEqual(data["version"], "V236")
        self.assertEqual(len(data["parameters"]), 8)
        self.assertEqual(len(data["teammate_eligible_parameters"]), 5)

    def test_api_rejects_invalid_teammate_selection(self):
        payload = {"schema_version": 1, "programs": ["aerodynamics"] * 3,
                   "teammate_parameters": ["front_wing", "engine_race_mode"]}
        request = Request(self.base + "/api/new-game/free-practice/plan",
                          data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
        with self.assertRaises(HTTPError) as caught:
            urlopen(request)
        self.assertEqual(caught.exception.code, 400)

    def test_new_game_screen_contains_three_session_controls(self):
        with urlopen(self.base + "/new-game") as response:
            html = response.read().decode("utf-8")
        self.assertIn("Essais libres — préparer les réglages", html)
        self.assertIn('id="fpSession1"', html)
        self.assertIn('id="fpSession2"', html)
        self.assertIn('id="fpSession3"', html)
        self.assertIn("api/new-game/free-practice/plan", html)
        self.assertIn("Valider les deux informations", html)


if __name__ == "__main__":
    unittest.main()
