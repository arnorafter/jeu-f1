import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V332.full_season_ai_simulation_v332 import (
    prepare_full_season_ai_plans_v332, run_full_season_ai_simulation_v332,
)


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
        self.assertTrue(all(len(plan.config.pit_plans) == 18 or len(plan.config.pit_plans) > 0 for plan in plans))
        self.assertTrue(all(
            car.initial_fuel_kg > 0 and car.setup_penalty_seconds_per_lap is not None
            for plan in plans for car in plan.cars
        ))
        self.assertTrue(all(
            len({car.profile.team for car in plan.cars}) == 6 for plan in plans
        ))

    def test_runs_full_18_gp_season_through_integrated_race_engine(self):
        dashboard = run_full_season_ai_simulation_v332()
        metadata = dashboard["simulation_metadata"]
        self.assertEqual(dashboard["completed_grands_prix"], 18)
        self.assertEqual(len(dashboard["rounds"]), 18)
        self.assertEqual(len(dashboard["driver_championship"]), 18)
        self.assertEqual(len(dashboard["team_championship"]), 6)
        self.assertEqual(metadata["race_count"], 18)
        self.assertTrue(metadata["setup_fuel_tyre_weather_vehicle_driver_integration"])
        self.assertFalse(metadata["human_team_selected"])
        self.assertEqual(metadata["safety_car_events_scheduled"], 0)
        self.assertTrue(all(
            len(round_data["classification"]) == 18
            for round_data in dashboard["rounds"]
        ))
        self.assertTrue(all(
            weather["rain_scenario"] == "DRY"
            for weather in dashboard["weather_by_gp"].values()
        ))


if __name__ == "__main__":
    unittest.main()
