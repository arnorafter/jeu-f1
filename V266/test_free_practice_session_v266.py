import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from V111 import f1_web_service_v111 as service
from V266.free_practice_session_v266 import (
    FreePracticeSessionError,
    build_public_practice_classification_v266,
    validate_practice_sessions_v266,
)


def choices():
    return [
        {
            "session": i,
            "programme": "race" if i % 2 else "qualifying",
            "technical_program": ("aerodynamics", "mechanical_grip", "braking")[i - 1],
            "fuel_percent": (10, 25, 50)[i - 1],
            "tyre_compound": ("soft", "medium", "hard")[i - 1],
        }
        for i in range(1, 4)
    ]


def rows():
    return [
        {
            "driver_id": f"D{i:02d}",
            "driver": f"Driver {i:02d}",
            "team": f"Team {i // 3}",
            "tyre_compound": ("soft", "medium", "hard")[i % 3],
            "elapsed_s": None if i == 17 else 90.0 + i / 100,
            "last_lap_s": None if i == 17 else 90.1 + i / 100,
            "programme": "qualifying",
            "technical_program": "aerodynamics",
            "fuel_percent": 10,
        }
        for i in range(18)
    ]


class FreePracticeSessionV266Tests(unittest.TestCase):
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

    def test_api_accepts_session_choices_and_classification(self):
        request = Request(
            self.base + "/api/new-game/free-practice/session",
            data=json.dumps({"schema_version": 1, "sessions": choices()}).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urlopen(request) as response:
            data = json.load(response)
        self.assertEqual(data["version"], "V266")
        self.assertEqual(data["session_count"], 3)
        request = Request(
            self.base + "/api/new-game/free-practice/classification",
            data=json.dumps({"schema_version": 1, "session": 1, "rows": rows()}).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urlopen(request) as response:
            data = json.load(response)
        self.assertEqual(len(data["classification"]), 18)
        self.assertNotIn("fuel_percent", data["classification"][0])
        self.assertNotIn("programme", data["classification"][0])
        self.assertNotIn("technical_program", data["classification"][0])

    def test_qualifying_sector_time_api_applies_driver_rating_only_to_q1_q2(self):
        for session, expected in (("Q1", 79.875), ("Q2", 79.875), ("EL1", 80.0)):
            request = Request(
                self.base + "/api/new-game/qualifying/sector-time",
                data=json.dumps({
                    "schema_version": 1, "gp": "Australia", "session": session,
                    "base_lap_time_s": 80.0, "qualifying_note": 90,
                }).encode(),
                headers={"Content-Type": "application/json"},
            )
            with urlopen(request) as response:
                data = json.load(response)
            self.assertEqual(len(data["sector_times_s"]), 3)
            self.assertEqual(len(data["cumulative_times_s"]), 3)
            self.assertAlmostEqual(data["lap_time_s"], expected, places=8)
            self.assertEqual(data["qualifying_effect_applied"], session in ("Q1", "Q2"))
            self.assertAlmostEqual(data["cumulative_times_s"][-1], expected, places=8)

    def test_new_game_screen_exposes_each_session_choice_and_classification_hook(self):
        with urlopen(self.base + "/new-game") as response:
            html = response.read().decode("utf-8")
        for field in ("fpOrientation1", "fpOrientation2", "fpOrientation3",
                      "fpFuel1", "fpFuel2", "fpFuel3",
                      "fpTyre1", "fpTyre2", "fpTyre3",
                      "fpSaveSessionChoices", "fpRenderClassificationV267", "./api/new-game/free-practice/simulate"):
            self.assertIn(field, html)
        for label in ("EL1 — programme", "EL2 — programme", "EL3 — programme"):
            self.assertIn(label, html)
        self.assertIn("Classement complet — EL", html)

    def test_api_rejects_bad_fuel(self):
        invalid = choices()
        invalid[0]["fuel_percent"] = 80
        request = Request(
            self.base + "/api/new-game/free-practice/session",
            data=json.dumps({"schema_version": 1, "sessions": invalid}).encode(),
            headers={"Content-Type": "application/json"},
        )
        with self.assertRaises(HTTPError) as caught:
            urlopen(request)
        self.assertEqual(caught.exception.code, 400)

    def test_all_four_fuel_percentages_are_accepted(self):
        for fuel in (10, 25, 50, 100):
            selected = choices()
            selected[0]["fuel_percent"] = fuel
            with self.subTest(fuel=fuel):
                self.assertEqual(validate_practice_sessions_v266(selected)["sessions"][0]["fuel_percent"], fuel)

    def test_three_sessions_accept_approved_choices(self):
        result = validate_practice_sessions_v266(choices())
        self.assertEqual(result["session_count"], 3)
        self.assertEqual([x["fuel_percent"] for x in result["sessions"]], [10, 25, 50])
        self.assertEqual(
            result["private_fields"],
            ["programme", "technical_program", "fuel_percent"],
        )

    def test_rejects_bad_session_order_fuel_programme_or_tyre(self):
        mutations = (
            lambda value: value[0].update(session=2),
            lambda value: value[1].update(fuel_percent=75),
            lambda value: value[2].update(programme="sprint"),
            lambda value: value[0].update(technical_program="unknown"),
            lambda value: value[0].update(tyre_compound="unknown"),
        )
        for mutate in mutations:
            invalid = choices()
            mutate(invalid)
            with self.subTest(invalid=invalid), self.assertRaises(FreePracticeSessionError):
                validate_practice_sessions_v266(invalid)

    def test_public_classification_is_complete_sorted_and_keeps_no_time(self):
        result = build_public_practice_classification_v266(list(reversed(rows())), 2)
        classification = result["classification"]
        self.assertEqual(len(classification), 18)
        self.assertEqual([x["position"] for x in classification], list(range(1, 19)))
        self.assertEqual(classification[-1]["status"], "no_time")
        self.assertEqual(classification[0]["gap_to_leader_s"], 0.0)
        self.assertIsNone(classification[-1]["gap_to_leader_s"])
        self.assertTrue(result["complete_classification"])

    def test_public_classification_shows_tyres_but_never_private_choices(self):
        result = build_public_practice_classification_v266(rows(), 1)
        for row in result["classification"]:
            self.assertIn(row["tyre_compound"], ("soft", "medium", "hard"))
            self.assertNotIn("programme", row)
            self.assertNotIn("technical_program", row)
            self.assertNotIn("fuel_percent", row)

    def test_rejects_incomplete_duplicate_or_nonfinite_classification(self):
        with self.assertRaisesRegex(FreePracticeSessionError, "exactly 18"):
            build_public_practice_classification_v266(rows()[:-1], 1)
        duplicate = rows()
        duplicate[-1]["driver_id"] = duplicate[0]["driver_id"]
        with self.assertRaisesRegex(FreePracticeSessionError, "unique"):
            build_public_practice_classification_v266(duplicate, 1)
        invalid_time = rows()
        invalid_time[0]["elapsed_s"] = float("nan")
        with self.assertRaisesRegex(FreePracticeSessionError, "finite"):
            build_public_practice_classification_v266(invalid_time, 1)


if __name__ == "__main__":
    unittest.main()
