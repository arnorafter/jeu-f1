from __future__ import annotations

import json
import threading
import unittest
from dataclasses import asdict
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from f1_race_physics_v40 import PhysicsConfig, Weather
from V111 import f1_web_service_v111 as service
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V116.f1_simplified_engine_inputs_v116 import build_simplified_circuit_profile_v116
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V267.free_practice_simulator_v267 import (
    FreePracticeSimulationError,
    SESSION_DURATION_MINUTES,
    _fuel_load_kg_v267,
    _fuel_reference_distance_km_v267,
    simulate_free_practice_session_v267,
)

SETUP = {
    "front_wing": 50, "rear_wing": 50, "ride_height": 50,
    "engine_race_mode": 50, "engine_qualifying_mode": 50,
    "suspension": 50, "brake_balance": 50, "differential": 50,
}


def choice(fuel=50, tyre="soft", orientation="race", session=1):
    return {
        "session": session, "programme": orientation,
        "technical_program": "aerodynamics",
        "fuel_percent": fuel, "tyre_compound": tyre,
    }


class FreePracticeSimulatorV267Tests(unittest.TestCase):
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

    def test_v40_fuel_model_has_burn_and_mass_effect_but_no_tank_capacity(self):
        values = asdict(PhysicsConfig())
        self.assertIn("fuel_burn_kg_per_km", values)
        self.assertIn("fuel_mass_time_s_per_kg_lap", values)
        self.assertNotIn("tank_capacity_kg", values)
        self.assertGreater(values["fuel_burn_kg_per_km"], 0)
        self.assertGreater(values["fuel_mass_time_s_per_kg_lap"], 0)

    def test_practice_fuel_reference_uses_each_gp_official_race_distance_plus_two_laps(self):
        for gp in OFFICIAL_GPS:
            reference = get_official_race_distance_v272(gp)
            expected = round(reference["race_distance_km"] + 2 * reference["circuit_length_km"], 6)
            self.assertEqual(_fuel_reference_distance_km_v267(gp), expected)

    def test_four_fuel_percentages_scale_the_physical_fuel_mass(self):
        reference = 96.0
        self.assertEqual(_fuel_load_kg_v267(10, reference), 9.6)
        self.assertEqual(_fuel_load_kg_v267(25, reference), 24.0)
        self.assertEqual(_fuel_load_kg_v267(50, reference), 48.0)
        self.assertEqual(_fuel_load_kg_v267(100, reference), 96.0)

    def test_rejects_setup_values_outside_the_full_zero_to_hundred_scale(self):
        invalid = dict(SETUP)
        invalid["front_wing"] = 101
        with self.assertRaisesRegex(FreePracticeSimulationError, "0 to 100"):
            simulate_free_practice_session_v267(
                "Abu Dhabi", "Ferrari", choice(), invalid,
            )

    def test_new_game_page_has_three_independent_eight_parameter_setup_sets(self):
        with urlopen(self.base + "/new-game") as response:
            html = response.read().decode("utf-8")
        for session in (1, 2, 3):
            for key in SETUP:
                field = f'id="fpSetup{session}_{key}"'
                self.assertIn(field, html)
        self.assertIn('id="fpClassificationTable1"', html)
        self.assertIn('id="fpClassificationTable2"', html)
        self.assertIn('id="fpClassificationTable3"', html)
        self.assertIn('min="0" max="100"', html)

    def test_new_game_preflights_all_three_sessions_before_any_physics_run(self):
        with urlopen(self.base + "/new-game") as response:
            html = response.read().decode("utf-8")
        guard = html.index("const unsupportedTyres=sessions.filter")
        validation = html.index('const validationResponse=await fetch("./api/new-game/free-practice/session"')
        simulation = html.index('fetch("./api/new-game/free-practice/simulate"', validation)
        self.assertLess(guard, validation)
        setup_preflight = html.index("const invalidSetups=[]")
        setup_checks = html.index("!Number.isInteger(value)||value<0||value>100", setup_preflight)
        self.assertLess(guard, setup_preflight)
        self.assertLess(setup_preflight, setup_checks)
        self.assertLess(setup_checks, validation)
        self.assertIn("Chaque valeur doit être un entier de 0 à 100", html)
        self.assertLess(validation, simulation)
        self.assertIn("Aucun classement partiel n’a été calculé", html)
        stage_results = html.index("const sessionResults=[]")
        render_results = html.index("fpRenderClassificationV267(i,sessionResults[i-1])")
        self.assertLess(stage_results, simulation)
        self.assertLess(simulation, render_results)
        self.assertIn('for(let i=1;i<=3;i++)document.getElementById("fpClassificationTable"+i).innerHTML=""', html)

    def test_simulates_complete_18_driver_public_classification(self):
        result = simulate_free_practice_session_v267(
            "Abu Dhabi", "Ferrari", choice(), SETUP, seed=2027,
        )
        self.assertEqual(result["version"], "V267")
        self.assertEqual(result["session_duration_minutes"], SESSION_DURATION_MINUTES)
        self.assertEqual(result["driver_count"], 18)
        self.assertEqual(len(result["classification"]), 18)
        self.assertTrue(result["tyres_visible"])
        self.assertTrue(result["fuel_orientation_and_technical_programme_hidden"])
        self.assertIn("official GP race distance", result["fuel_load_basis"])
        self.assertFalse(result["hidden_optima_exposed"])
        for row in result["classification"]:
            self.assertIn(row["tyre_compound"], ("soft", "medium", "hard"))
            self.assertNotIn("fuel_percent", row)
            self.assertNotIn("programme", row)
            self.assertNotIn("technical_program", row)
            self.assertNotIn("setup_penalty_s_per_lap_internal", row)
        self.assertEqual(
            [row["position"] for row in result["classification"]],
            list(range(1, 19)),
        )

    def test_all_three_sessions_and_all_four_fuel_choices_are_accepted(self):
        for session in (1, 2, 3):
            for fuel in (10, 25, 50, 100):
                with self.subTest(session=session, fuel=fuel):
                    result = simulate_free_practice_session_v267(
                        "Abu Dhabi", "Ferrari",
                        choice(fuel=fuel, session=session), SETUP, seed=2027,
                    )
                    self.assertEqual(result["session"], session)
                    self.assertEqual(len(result["classification"]), 18)

    def test_rain_tyres_are_blocked_until_physics_is_integrated(self):
        for tyre in ("intermediate", "wet"):
            with self.subTest(tyre=tyre), self.assertRaisesRegex(
                FreePracticeSimulationError, "wet tyres remain blocked|intermediate and wet tyres remain blocked"
            ):
                simulate_free_practice_session_v267(
                    "Abu Dhabi", "Ferrari", choice(tyre=tyre), SETUP,
                )

    def test_hockenheim_and_nurburgring_remain_on_calendar_but_fail_closed_without_anchors(self):
        self.assertIn("Hockenheim", OFFICIAL_GPS)
        self.assertIn("Nürburgring", OFFICIAL_GPS)
        for gp in ("Hockenheim", "Nürburgring"):
            with self.subTest(gp=gp), self.assertRaisesRegex(
                FreePracticeSimulationError, "No approved base lap-time anchor"
            ):
                simulate_free_practice_session_v267(gp, "Ferrari", choice(), SETUP)

    def test_api_runs_physics_and_returns_only_public_classification(self):
        payload = {
            "schema_version": 1, "gp": "Abu Dhabi", "player_team": "Ferrari",
            "choice": choice(), "player_setup": SETUP, "seed": 2027,
        }
        request = Request(
            self.base + "/api/new-game/free-practice/simulate",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urlopen(request) as response:
            result = json.load(response)
        self.assertEqual(result["version"], "V267")
        self.assertEqual(len(result["classification"]), 18)
        self.assertTrue(all("tyre_compound" in row for row in result["classification"]))
        self.assertTrue(all("fuel_percent" not in row for row in result["classification"]))

    def test_api_rejects_wet_tyre_choice(self):
        payload = {
            "schema_version": 1, "gp": "Abu Dhabi", "player_team": "Ferrari",
            "choice": choice(tyre="wet"), "player_setup": SETUP, "seed": 2027,
        }
        request = Request(
            self.base + "/api/new-game/free-practice/simulate",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        with self.assertRaises(HTTPError) as caught:
            urlopen(request)
        self.assertEqual(caught.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
