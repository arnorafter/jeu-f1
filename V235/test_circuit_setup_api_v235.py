"""V235 regression tests for visible, explicitly provisional circuit setup advice."""
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import urlopen
from urllib.error import HTTPError

from V111 import f1_web_service_v111 as service
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS


class CircuitSetupApiV235Tests(unittest.TestCase):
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

    def test_api_exposes_all_18_setups_in_official_order(self):
        with urlopen(self.base + "/api/new-game/setup-baselines") as response:
            data = json.load(response)
        self.assertEqual(data["circuit_count"], 18)
        self.assertEqual(tuple(row["gp"] for row in data["profiles"]), OFFICIAL_GPS)
        self.assertEqual(
            data["usage_policy"],
            "provisional_baselines_only; player_selected_race_setups_applied_via_V253",
        )
        for row in data["profiles"]:
            self.assertEqual(
                set(row["recommended_setup"]),
                {
                    "aileron_avant_charge_1_10", "aileron_arriere_charge_1_10",
                    "hauteur_de_caisse", "mode_moteur_course",
                    "mode_moteur_qualification", "suspension",
                    "repartition_freinage", "differentiel", "interpretation",
                },
            )

    def test_api_can_filter_one_circuit(self):
        with urlopen(self.base + "/api/new-game/setup-baselines?gp=Monza") as response:
            data = json.load(response)
        self.assertEqual(data["circuit_count"], 1)
        self.assertEqual(data["profiles"][0]["gp"], "Monza")
        self.assertLessEqual(data["profiles"][0]["recommended_setup"]["aileron_arriere_charge_1_10"], 5)

    def test_unknown_circuit_returns_404(self):
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.base + "/api/new-game/setup-baselines?gp=Atlantis")
        self.assertEqual(caught.exception.code, 404)
        self.assertEqual(json.loads(caught.exception.read())["error"], "unknown_grand_prix")

    def test_new_game_screen_displays_setup_selector(self):
        with urlopen(self.base + "/new-game") as response:
            html = response.read().decode("utf-8")
        self.assertIn("Réglages conseillés par circuit", html)
        self.assertIn('id="setupGp"', html)
        self.assertIn('id="setupBaseline"', html)
        self.assertIn("api/new-game/setup-baselines", html)
        self.assertIn("V253 calcule et applique leur malus", html)


if __name__ == "__main__":
    unittest.main()
