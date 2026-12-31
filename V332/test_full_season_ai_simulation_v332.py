import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V332.full_season_ai_simulation_v332 import prepare_full_season_ai_plans_v332


class FullSeasonAISimulationV332Tests(unittest.TestCase):
    def test_prepares_all_18_rounds_with_324_setup_and_tyre_decisions(self):
        plans, report = prepare_full_season_ai_plans_v332()
        self.assertEqual(len(plans), 18)
        self.assertEqual(tuple(plan.gp for plan in plans), OFFICIAL_GPS)
        self.assertEqual(report["driver_count"], 18)
        self.assertEqual(report["team_count"], 6)
        self.assertEqual(report["setup"]["finalized_engineer_fiches"], 18 * 18)
        self.assertEqual(report["setup"]["setup_values"], 18 * 18 * 8)
        self.assertEqual(report["tyres"]["driver_gp_decisions"], 18 * 18)
        self.assertTrue(all(plan.config.require_setup_penalty for plan in plans))
        self.assertTrue(all(len(plan.config.pit_plans) > 0 for plan in plans))
        self.assertTrue(all(
            car.initial_fuel_kg > 0 and car.setup_penalty_seconds_per_lap is not None
            for plan in plans for car in plan.cars
        ))
        self.assertTrue(all(
            len({car.profile.team for car in plan.cars}) == 6 for plan in plans
        ))

    def test_all_ai_setup_and_tyre_policies_are_declared(self):
        _, report = prepare_full_season_ai_plans_v332()
        self.assertEqual(report["setup"]["practice_policy"], "V254")
        self.assertEqual(report["setup"]["engineer_range_policy"], "V322")
        self.assertEqual(report["tyres"]["strategy_policy"], "V287")
        self.assertTrue(report["setup"]["hidden_optima_read"] is False)
        self.assertTrue(report["tyres"]["slick_compounds_only"])


if __name__ == "__main__":
    unittest.main()
