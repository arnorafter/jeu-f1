import unittest
import inspect

import V254.ai_free_practice_agent_v254 as ai_module

from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS, OFFICIAL_GPS
from V254.ai_free_practice_agent_v254 import (
    AIFreePracticeError, build_opponent_practice_plan_v254,
)


class AIFreePracticeAgentV254Tests(unittest.TestCase):
    def test_all_five_opponent_teams_and_fifteen_drivers_get_three_sessions(self):
        result = build_opponent_practice_plan_v254("Monza", "Ferrari")
        self.assertEqual(result["opponent_team_count"], 5)
        self.assertEqual(result["opponent_driver_count"], 15)
        self.assertEqual({row["team"] for row in result["teams"]}, set(OFFICIAL_TEAMS) - {"Ferrari"})
        for team in result["teams"]:
            self.assertEqual(len(team["drivers"]), 3)
            for driver in team["drivers"]:
                self.assertEqual(len(driver["sessions"]), 3)
                self.assertEqual(len(driver["selected_setup"]), 8)
                self.assertTrue(all(type(v) is int and 0 <= v <= 100 for v in driver["selected_setup"].values()))
                self.assertFalse(driver["hidden_optima_read"])

    def test_eight_setup_controls_are_complete_and_in_range(self):
        result = build_opponent_practice_plan_v254("Zandvoort", "McLaren")
        for team in result["teams"]:
            for driver in team["drivers"]:
                self.assertEqual(set(driver["selected_setup"]), {
                    "front_wing", "rear_wing", "ride_height", "engine_race_mode",
                    "engine_qualifying_mode", "suspension", "brake_balance", "differential",
                })
                self.assertTrue(all(0 <= value <= 100 for value in driver["selected_setup"].values()))

    def test_seeded_choices_are_reproducible_but_change_with_seed(self):
        a = build_opponent_practice_plan_v254("Monza", "Ferrari", seed=1)
        b = build_opponent_practice_plan_v254("Monza", "Ferrari", seed=1)
        c = build_opponent_practice_plan_v254("Monza", "Ferrari", seed=2)
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)

    def test_skill_controls_estimate_precision(self):
        result = build_opponent_practice_plan_v254("Monza", "Ferrari")
        drivers = [d for team in result["teams"] for d in team["drivers"]]
        ordered = sorted(drivers, key=lambda d: d["driver_setup_skill"])
        if ordered[0]["driver_setup_skill"] < ordered[-1]["driver_setup_skill"]:
            self.assertGreaterEqual(
                ordered[0]["estimated_setup_error_radius_points"],
                ordered[-1]["estimated_setup_error_radius_points"],
            )

    def test_rivals_use_same_three_session_widths_and_two_teammate_clues(self):
        result = build_opponent_practice_plan_v254("Monza", "Ferrari")
        for team in result["teams"]:
            for driver in team["drivers"]:
                self.assertEqual(len(driver["teammate_feedback_parameters"]), 2)
                self.assertTrue(set(driver["teammate_feedback_parameters"]).issubset(
                    set(driver["information_width_points"])
                ))
                self.assertTrue(all(
                    driver["per_parameter_error_radius_points"][key] >= 0
                    for key in driver["selected_setup"]
                ))

    def test_ai_module_has_no_hidden_optima_or_calibration_imports(self):
        source = inspect.getsource(ai_module)
        imports = [
            line.strip() for line in source.splitlines()
            if line.strip().startswith(("from ", "import "))
        ]
        self.assertTrue(all(
            not any(secret in line for secret in ("V238", "V239", "V240", "V244", "V248", "V249", "V250", "V251"))
            for line in imports
        ))
        self.assertIn("public circuit geometry", source)
        self.assertIn("same three-session information widths", source)

    def test_invalid_team_and_circuit_are_rejected(self):
        with self.assertRaises(AIFreePracticeError):
            build_opponent_practice_plan_v254("Monza", "Audi")
        with self.assertRaises(AIFreePracticeError):
            build_opponent_practice_plan_v254("Monaco", "Ferrari")
        self.assertEqual(len(OFFICIAL_GPS), 18)


if __name__ == "__main__":
    unittest.main()
