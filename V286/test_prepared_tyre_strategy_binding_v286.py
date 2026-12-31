from dataclasses import replace
import unittest

from fixtures_v117 import synthetic_complete_input
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V117.f1_season_plan_builder_v117 import build_season_plans_v117
from f1_integrated_race_engine_v91 import PitPlanV91
from V286.prepared_tyre_strategy_binding_v286 import (
    PreparedTyreStrategyBindingError, bind_prepared_tyre_strategies_v286,
)


class PreparedTyreStrategyBindingV286Tests(unittest.TestCase):
    def setUp(self):
        plans = build_season_plans_v117(synthetic_complete_input())
        cleaned = []
        for plan in plans:
            cars = tuple(
                replace(car, starting_compound="Soft",
                        setup_penalty_seconds_per_lap=(0.12 if car.profile.team == "Ferrari" else car.setup_penalty_seconds_per_lap))
                for car in plan.cars
            )
            cleaned.append(replace(plan, cars=cars, config=replace(plan.config, pit_plans=())))
        self.plans = tuple(cleaned)
        self.by_team = {
            team: tuple(car.profile.driver for car in self.plans[0].cars if car.profile.team == team)
            for team in OFFICIAL_TEAMS
        }

    def player_choices(self):
        return {
            gp: {
                driver: {"starting_compound": "Soft",
                         "pit_stops": [{"lap": 2, "compound": "Hard"}]}
                for driver in self.by_team["Ferrari"]
            }
            for gp in OFFICIAL_GPS
        }

    @staticmethod
    def ai_policy(gp, team, drivers, race_laps, seed):
        return {
            driver: {"starting_compound": "Medium",
                     "pit_stops": [{"lap": 2, "compound": "Hard"}]}
            for driver in drivers
        }

    def test_binds_all_324_decisions_and_90_ai_team_calls(self):
        result, report = bind_prepared_tyre_strategies_v286(
            self.plans, "Ferrari", self.player_choices(), self.ai_policy, seed=77
        )
        self.assertEqual(len(result), 18)
        self.assertEqual(report["driver_decisions"], 324)
        self.assertEqual(report["opponent_team_policy_calls"], 90)
        self.assertEqual(report["opponent_driver_decisions"], 270)
        self.assertEqual(report["explicit_pit_stops"], 18 * 18)
        self.assertTrue(report["two_slick_compounds_enforced_by_v94"])
        self.assertTrue(report["prepared_v257_setup_penalties_preserved"])
        self.assertTrue(all(len(plan.config.pit_plans) == 18 for plan in result))

    def test_preserves_setup_penalties_and_changes_player_compounds_per_gp(self):
        choices = self.player_choices()
        for driver in self.by_team["Ferrari"]:
            choices[OFFICIAL_GPS[0]][driver]["starting_compound"] = "Soft"
            choices[OFFICIAL_GPS[1]][driver]["starting_compound"] = "Medium"
        result, _ = bind_prepared_tyre_strategies_v286(
            self.plans, "Ferrari", choices, self.ai_policy
        )
        first = {car.profile.driver: car for car in result[0].cars}
        second = {car.profile.driver: car for car in result[1].cars}
        for driver in self.by_team["Ferrari"]:
            self.assertEqual(first[driver].starting_compound, "Soft")
            self.assertEqual(second[driver].starting_compound, "Medium")
            self.assertEqual(first[driver].setup_penalty_seconds_per_lap, 0.12)
            self.assertEqual(second[driver].setup_penalty_seconds_per_lap, 0.12)

    def test_rejects_missing_rival_decision(self):
        def incomplete(gp, team, drivers, race_laps, seed):
            rows = dict(self.ai_policy(gp, team, drivers, race_laps, seed))
            rows.pop(drivers[0])
            return rows
        with self.assertRaisesRegex(PreparedTyreStrategyBindingError, "exactly its three drivers"):
            bind_prepared_tyre_strategies_v286(
                self.plans, "Ferrari", self.player_choices(), incomplete
            )

    def test_rejects_missing_player_round(self):
        choices = self.player_choices()
        choices.pop(OFFICIAL_GPS[-1])
        with self.assertRaisesRegex(PreparedTyreStrategyBindingError, "all 18 Grand Prix"):
            bind_prepared_tyre_strategies_v286(
                self.plans, "Ferrari", choices, self.ai_policy
            )

    def test_rejects_existing_pit_plans_instead_of_overwriting_them(self):
        plan = self.plans[0]
        changed = (replace(plan, config=replace(plan.config, pit_plans=(
            PitPlanV91(lap=2, car_id=plan.cars[0].car_id, compound="Medium"),
        ))),) + self.plans[1:]
        with self.assertRaisesRegex(PreparedTyreStrategyBindingError, "refuses to overwrite"):
            bind_prepared_tyre_strategies_v286(
                changed, "Ferrari", self.player_choices(), self.ai_policy
            )


if __name__ == "__main__":
    unittest.main()
