from __future__ import annotations

import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen

from V111 import f1_web_service_v111 as service

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
from V117.fixtures_v117 import synthetic_complete_input
from V257.opponent_ai_season_binding_v257 import (
    OpponentSeasonBindingError, prepare_opponent_ai_season_v257,
)
from V119.f1_season_launcher_v119 import prepare_season_plans_v119


def ai_payload():
    payload = synthetic_complete_input()
    payload["player_team"] = "Ferrari"
    payload["opponent_ai_enabled"] = True
    payload["opponent_ai_seed"] = 2027
    player_drivers = [
        profile.driver for profile in load_driver_profiles_v116()
        if profile.team == "Ferrari"
    ]
    parameters = (
        "front_wing", "rear_wing", "ride_height", "engine_race_mode",
        "engine_qualifying_mode", "suspension", "brake_balance", "differential",
    )
    payload["player_setups_by_gp"] = {
        gp: {
            driver: {parameter: 50 for parameter in parameters}
            for driver in player_drivers
        }
        for gp in OFFICIAL_GPS
    }
    payload["engineer_setup_ranges_by_gp_driver"] = {
        gp: {
            driver: {
                "finalized": True, "gp": gp, "driver": driver,
                "parameters": {
                    parameter: {"range_min": 40, "range_max": 60}
                    for parameter in parameters
                },
            }
            for driver in player_drivers
        }
        for gp in OFFICIAL_GPS
    }
    return payload


class OpponentAISeasonBindingV257Tests(unittest.TestCase):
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

    def test_validate_engine_inputs_api_reports_race_setup_penalty_bound(self):
        request = Request(
            self.base + "/api/new-game/validate-engine-inputs",
            data=json.dumps(ai_payload()).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request) as response:
            result = json.load(response)
        self.assertEqual(result["status"], "validated_not_started")
        self.assertFalse(result["simulation_started"])
        self.assertTrue(result["engine_plans_ready"])
        self.assertEqual(result["opponent_ai"]["human_setup_fiche_count"], 54)
        self.assertEqual(result["opponent_ai"]["human_setup_values_validated"], 432)
        self.assertTrue(result["setup_integration"]["setup_penalty_applied_to_race"])
        self.assertIn("V253", result["setup_integration"]["message"])

    def test_all_five_rival_teams_are_bound_to_all_18_real_race_plans(self):
        plans, report = prepare_opponent_ai_season_v257(ai_payload())
        self.assertEqual(len(plans), 18)
        self.assertEqual(tuple(plan.gp for plan in plans), OFFICIAL_GPS)
        self.assertEqual(report["rival_team_count"], 5)
        self.assertEqual(report["rival_driver_count"], 15)
        self.assertEqual(report["human_driver_count"], 3)
        self.assertEqual(report["human_setup_fiche_count"], 54)
        self.assertEqual(report["human_setup_values_validated"], 432)
        self.assertTrue(report["human_engineer_ranges_validated"])
        self.assertTrue(report["all_18_drivers_have_approved_race_setup_penalty"])
        for plan in plans:
            self.assertEqual(len(plan.cars), 18)
            self.assertTrue(plan.config.require_setup_penalty)
            self.assertTrue(all(car.setup_penalty_seconds_per_lap is not None
                                for car in plan.cars))

    def test_v119_prepares_all_18_race_plans_with_checked_human_and_ai_setups(self):
        plans, preparation = prepare_season_plans_v119(ai_payload())
        self.assertEqual(len(plans), 18)
        self.assertEqual(preparation["opponent_ai"]["human_setup_fiche_count"], 54)
        self.assertEqual(preparation["opponent_ai"]["human_setup_values_validated"], 432)
        self.assertTrue(preparation["opponent_ai"]["human_engineer_ranges_validated"])
        for plan in plans:
            self.assertTrue(plan.config.require_setup_penalty)
            self.assertEqual(len(plan.cars), 18)
            self.assertTrue(all(car.setup_penalty_seconds_per_lap is not None for car in plan.cars))

    def test_ai_uses_three_sessions_and_two_teammate_clues_without_hidden_optima(self):
        _, report = prepare_opponent_ai_season_v257(ai_payload())
        for gp in report["practice_by_gp"]:
            self.assertEqual(gp["rival_driver_count"], 15)
            for team in gp["rival_decisions"]:
                for driver in team["drivers"]:
                    self.assertEqual(len(driver["sessions"]), 3)
                    self.assertEqual(len(driver["teammate_feedback_parameters"]), 2)
                    self.assertEqual(len(driver["selected_setup"]), 8)
            self.assertFalse(gp["hidden_optima_read"])
        self.assertFalse(report["hidden_optima_exposed"])
        self.assertTrue(report["rivals_use_same_information_policy_as_human"])

    def test_missing_final_engineer_fiche_blocks_binding(self):
        payload = ai_payload()
        payload["engineer_setup_ranges_by_gp_driver"].pop(OFFICIAL_GPS[-1])
        with self.assertRaisesRegex(OpponentSeasonBindingError, "all 54 human driver/GP fiches"):
            prepare_opponent_ai_season_v257(payload)

    def test_selected_value_outside_final_engineer_range_is_rejected(self):
        payload = ai_payload()
        gp = OFFICIAL_GPS[0]
        driver = next(iter(payload["player_setups_by_gp"][gp]))
        payload["player_setups_by_gp"][gp][driver]["front_wing"] = 61
        with self.assertRaisesRegex(OpponentSeasonBindingError, "outside finalized engineer range"):
            prepare_opponent_ai_season_v257(payload)

    def test_engineer_fiche_identity_must_match_gp_and_driver(self):
        payload = ai_payload()
        gp = OFFICIAL_GPS[0]
        driver = next(iter(payload["engineer_setup_ranges_by_gp_driver"][gp]))
        payload["engineer_setup_ranges_by_gp_driver"][gp][driver]["driver"] = "Another driver"
        with self.assertRaisesRegex(OpponentSeasonBindingError, "identity does not match"):
            prepare_opponent_ai_season_v257(payload)

    def test_missing_human_setup_blocks_binding_instead_of_guessing(self):
        payload = ai_payload()
        payload["player_setups_by_gp"].pop(OFFICIAL_GPS[-1])
        with self.assertRaisesRegex(OpponentSeasonBindingError, "all 18 Grand Prix"):
            prepare_opponent_ai_season_v257(payload)

    def test_opponent_ai_cannot_receive_another_team_as_player(self):
        payload = ai_payload()
        payload["player_team"] = "A fictional team"
        with self.assertRaisesRegex(OpponentSeasonBindingError, "six official"):
            prepare_opponent_ai_season_v257(payload)


if __name__ == "__main__":
    unittest.main(verbosity=2)
