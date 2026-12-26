import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen

from V111 import f1_web_service_v111 as service


class OpponentAndWetTyreApiV254V255Tests(unittest.TestCase):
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

    def post(self, path, payload):
        request = Request(
            self.base + path, data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urlopen(request) as response:
            return json.load(response)

    def test_ai_endpoint_returns_five_rivals_and_three_sessions_each(self):
        data = self.post("/api/new-game/ai-practice/plan", {
            "schema_version": 1, "gp": "Monza", "player_team": "Ferrari",
            "season": 2027, "seed": 2027,
        })
        self.assertEqual(data["opponent_team_count"], 5)
        self.assertEqual(data["opponent_driver_count"], 15)
        self.assertTrue(all(len(team["drivers"]) == 3 for team in data["teams"]))
        self.assertTrue(all(len(driver["sessions"]) == 3
                            for team in data["teams"] for driver in team["drivers"]))

    def test_tyre_endpoint_returns_ambiguity_at_25_by_segment(self):
        data = self.post("/api/new-game/tyre-window", {
            "schema_version": 1, "gp": "Abu Dhabi",
            "wetness_by_segment": {
                "straight": 25, "fast": 25, "medium": 25, "slow": 25,
            },
        })
        self.assertEqual(data["recommended_compounds"], ["DRY", "INTERMEDIATE"])
        self.assertEqual(data["decision_status"], "AMBIGUOUS")
        self.assertEqual(data["transition_portion_count"], data["portion_count"])

    def test_new_game_screen_exposes_both_interactive_previews(self):
        with urlopen(self.base + "/new-game") as response:
            html = response.read().decode("utf-8")
        self.assertIn('id="aiPracticePreview"', html)
        self.assertIn('id="wetTyreAnalyse"', html)
        self.assertIn("/api/new-game/ai-practice/plan", html)
        self.assertIn("/api/new-game/tyre-window", html)


if __name__ == "__main__":
    unittest.main()
