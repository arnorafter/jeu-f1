"""V322 tests for real numeric engineer recommendation intervals."""
import json, threading, unittest
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from V111 import f1_web_service_v111 as service
from V236.free_practice_planner_v236 import PROGRAMS, PARAMETER_ORDER
from V114.f1_new_game_setup_v114 import load_official_roster_v114
from V322.engineer_setup_ranges_v322 import build_engineer_setup_ranges_v322

class EngineerSetupRangesV322Tests(unittest.TestCase):
    def test_initial_ranges_cover_eight_controls_and_use_70_points(self):
        report = build_engineer_setup_ranges_v322("Monza")
        self.assertEqual(len(report["parameters"]), 8)
        self.assertEqual({row["key"] for row in report["parameters"]}, set(PARAMETER_ORDER))
        self.assertFalse(report["finalized"])
        for row in report["parameters"]:
            self.assertEqual(row["information_width_points"], 70)
            self.assertEqual(row["range_min"], max(0, row["estimate"] - 35))
            self.assertEqual(row["range_max"], min(100, row["estimate"] + 35))
            self.assertTrue(0 <= row["range_min"] <= row["range_max"] <= 100)

    def test_each_completed_session_progressively_narrows_a_tested_parameter(self):
        reports = [
            build_engineer_setup_ranges_v322("Monza", ["aerodynamics"] * count)
            for count in range(4)
        ]
        rows = [{row["key"]: row for row in report["parameters"]} for report in reports]
        front = [rows[count]["front_wing"] for count in range(4)]
        self.assertEqual([row["information_width_points"] for row in front], [70, 30, 13, 5])
        self.assertEqual([row["test_count"] for row in front], [0, 1, 2, 3])
        self.assertTrue(all(
            0 <= row["range_min"] <= row["range_max"] <= 100
            for report in rows for row in report.values()
        ))
        widths = [row["range_max"] - row["range_min"] for row in front]
        self.assertTrue(all(widths[i + 1] < widths[i] for i in range(3)))

    def test_two_teammate_clues_refine_only_two_untested_parameters(self):
        programs = ["aerodynamics"] * 3
        intermediate = build_engineer_setup_ranges_v322("Monza", programs)
        chosen = intermediate["teammate_eligible_parameters"][:2]
        driver = load_official_roster_v114()[0]
        final = build_engineer_setup_ranges_v322("Monza", programs, chosen, driver=driver["driver"])
        by_key = {row["key"]: row for row in final["parameters"]}
        self.assertTrue(final["finalized"])
        self.assertEqual(final["driver"], driver["driver"])
        self.assertEqual(final["driver_setup_skill"], int(driver["setup"]))
        for key in chosen:
            self.assertTrue(by_key[key]["teammate_feedback"])
            self.assertEqual(by_key[key]["information_width_points"], 30)
        self.assertEqual(by_key["front_wing"]["information_width_points"], 5)

    def test_driver_setup_skill_caps_the_engineer_radius_like_v254(self):
        driver = load_official_roster_v114()[0]
        report = build_engineer_setup_ranges_v322("Monza", driver=driver["driver"])
        expected = max(4, min(42, round(42 - .78 * (int(driver["setup"]) - 60))))
        self.assertEqual(report["engineer_error_radius_points"], expected)
        row = next(item for item in report["parameters"] if item["key"] == "front_wing")
        self.assertEqual(row["error_radius_points"], max(2, min(expected, 35)))

    def test_rejects_invalid_teammate_feedback(self):
        with self.assertRaisesRegex(ValueError, "after all three"):
            build_engineer_setup_ranges_v322("Monza", ["aerodynamics"], ["engine_race_mode", "engine_qualifying_mode"])
        with self.assertRaisesRegex(ValueError, "not tested"):
            build_engineer_setup_ranges_v322("Monza", ["aerodynamics"] * 3, ["front_wing", "engine_race_mode"])

    def test_rejects_invalid_gp_and_session_count(self):
        with self.assertRaises(ValueError): build_engineer_setup_ranges_v322("Monaco")
        with self.assertRaises(ValueError): build_engineer_setup_ranges_v322("Monza", ["aerodynamics"] * 4)

    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), service.F1Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True); cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join(timeout=2)

    def test_initial_ranges_allow_no_selected_driver(self):
        report = build_engineer_setup_ranges_v322("Monza", driver="")
        self.assertIsNone(report["driver"])
        self.assertIsNone(report["driver_setup_skill"])
        self.assertEqual(len(report["parameters"]), 8)

    def test_api_returns_initial_and_final_numeric_ranges(self):
        def post(payload):
            req = Request(self.base + "/api/new-game/engineer-ranges", data=json.dumps(payload).encode(), headers={"Content-Type":"application/json"})
            with urlopen(req) as response: return json.load(response)
        initial = post({"schema_version":1,"gp":"Monza","programs":[],"teammate_parameters":[]})
        self.assertEqual(initial["version"], "V322"); self.assertEqual(len(initial["parameters"]), 8); self.assertFalse(initial["finalized"])
        programs = ["aerodynamics"] * 3
        intermediate = post({"schema_version":1,"gp":"Monza","programs":programs,"teammate_parameters":[]})
        chosen = intermediate["teammate_eligible_parameters"][:2]
        driver = load_official_roster_v114()[0]["driver"]
        final = post({"schema_version":1,"gp":"Monza","programs":programs,"teammate_parameters":chosen,"driver":driver})
        self.assertTrue(final["finalized"]); self.assertEqual(final["driver"], driver)

    def test_new_game_screen_exposes_initial_ranges_and_manual_bounded_setup(self):
        with urlopen(self.base + "/new-game") as response:
            html = response.read().decode("utf-8")
        self.assertIn("fpInitial", html)
        self.assertIn("/api/new-game/engineer-ranges", html)
        self.assertIn("f1-engineer-ranges-updated", html)
        self.assertIn("range_min", html)
        self.assertIn("range_max", html)
        self.assertIn("choisi automatiquement", html)
        self.assertIn('driver:document.getElementById("playerSetupDriver").value||null', html)
        self.assertIn("syncPlayerGpFromRecommendations", html)
        self.assertIn("syncRecommendationsFromPlayerGp", html)
        self.assertIn('playerGpSelect.dispatchEvent(new Event("change"))', html)
        self.assertIn("return !!bounds&&raw!==undefined", html)
        self.assertIn("result[gpAliases[gp]||gp]=byDriver", html)
        self.assertIn("Terminer EL1–EL3 et les deux retours ingénieur", html)
        self.assertIn("(!bounds?'disabled':'')", html)
        self.assertIn("rangeRecord.finalized===true", html)
        self.assertIn("rangeRecord.gp===rangeGp&&rangeRecord.driver===driver", html)
        self.assertIn("finalized:true,gp:data.gp,driver:data.driver", html)
        self.assertIn("engineer_setup_ranges_by_gp_driver:storedDraft.engineer_setup_ranges_by_gp_driver||{}", html)

    def test_api_rejects_invalid_payload(self):
        req = Request(self.base + "/api/new-game/engineer-ranges", data=json.dumps({"schema_version":1,"gp":"Monaco","programs":[],"teammate_parameters":[]}).encode(), headers={"Content-Type":"application/json"})
        with self.assertRaises(HTTPError) as caught: urlopen(req)
        self.assertEqual(caught.exception.code, 400)

    def test_all_18_official_grands_prix_return_eight_bounded_ranges(self):
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
        for gp in OFFICIAL_GPS:
            with self.subTest(gp=gp):
                report = build_engineer_setup_ranges_v322(gp)
                self.assertEqual(len(report["parameters"]), 8)
                self.assertEqual([row["key"] for row in report["parameters"]], list(PARAMETER_ORDER))
                for row in report["parameters"]:
                    self.assertIsInstance(row["estimate"], int)
                    self.assertTrue(0 <= row["range_min"] <= row["estimate"] <= row["range_max"] <= 100)

    def test_rejects_missing_extra_and_malformed_geometry_estimates(self):
        from V322 import engineer_setup_ranges_v322 as module
        valid = {key: 50 for key in PARAMETER_ORDER}
        cases = [
            ({key: value for key, value in valid.items() if key != PARAMETER_ORDER[0]}, "exactly the eight"),
            ({**valid, "unexpected": 50}, "exactly the eight"),
            ({**valid, PARAMETER_ORDER[0]: True}, "finite and within"),
            ({**valid, PARAMETER_ORDER[0]: float("nan")}, "finite and within"),
            ({**valid, PARAMETER_ORDER[0]: float("inf")}, "finite and within"),
            ({**valid, PARAMETER_ORDER[0]: "50"}, "finite and within"),
            ({**valid, PARAMETER_ORDER[0]: -1}, "finite and within"),
            ({**valid, PARAMETER_ORDER[0]: 101}, "finite and within"),
        ]
        for estimates, message in cases:
            with self.subTest(estimates=estimates):
                with patch.object(module, "_geometry_baseline", return_value=estimates):
                    with self.assertRaisesRegex(ValueError, message):
                        module.build_engineer_setup_ranges_v322("Monza")

if __name__ == "__main__": unittest.main()
