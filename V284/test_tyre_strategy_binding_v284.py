from __future__ import annotations

import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS, load_official_roster_v114
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V284.tyre_strategy_binding_v284 import (
    TyreStrategyBindingError, bind_tyre_strategies_v284,
)


class TyreStrategyBindingV284Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.roster = load_official_roster_v114()
        cls.by_team = {
            team: [row["driver"] for row in cls.roster if row["team"] == team]
            for team in OFFICIAL_TEAMS
        }

    def payload(self):
        return {
            "schema_version": 1,
            "season_name": "V284 test season",
            "drivers": [
                {"driver": row["driver"], "initial_fuel_kg": 100.0,
                 "starting_compound": "Soft"}
                for row in self.roster
            ],
            "rounds": [
                {
                    "gp": gp,
                    "air_temp_c": 25.0,
                    "track_temp_c": 35.0,
                    "pit_lane_loss_s": 22.0,
                    "seed": index + 1,
                    "pit_plans": [],
                    "safety_car": None,
                }
                for index, gp in enumerate(OFFICIAL_GPS)
            ],
        }

    def player_choices(self):
        return {
            gp: {
                driver: {
                    "starting_compound": ("Soft" if index % 2 == 0 else "Medium"),
                    "pit_stops": [{"lap": 10, "compound": "Hard"}],
                }
                for index, driver in enumerate(self.by_team["Ferrari"])
            }
            for gp in OFFICIAL_GPS
        }

    @staticmethod
    def ai_policy(gp, team, drivers, race_laps, seed):
        return {
            driver: {
                "starting_compound": "Soft",
                "pit_stops": [{"lap": min(10, race_laps - 1), "compound": "Medium"}],
            }
            for driver in drivers
        }

    def test_builds_all_18_rounds_and_324_driver_decisions(self):
        plans, report = bind_tyre_strategies_v284(
            self.payload(), "Ferrari", self.player_choices(), self.ai_policy, seed=77
        )
        self.assertEqual(len(plans), 18)
        self.assertEqual(report["driver_decisions"], 18 * 18)
        self.assertEqual(report["opponent_team_policy_calls"], 18 * 5)
        self.assertTrue(report["per_gp_starting_compounds"])
        self.assertTrue(report["two_slick_compounds_enforced_by_v94"])
        self.assertEqual(plans[0].cars[0].starting_compound, "Soft")
        self.assertEqual(len(plans[0].config.pit_plans), 18)

    def test_starting_compound_can_change_between_grand_prix(self):
        choices = self.player_choices()
        for driver in self.by_team["Ferrari"]:
            choices[OFFICIAL_GPS[0]][driver]["starting_compound"] = "Soft"
            choices[OFFICIAL_GPS[1]][driver]["starting_compound"] = "Medium"
        plans, _ = bind_tyre_strategies_v284(
            self.payload(), "Ferrari", choices, self.ai_policy
        )
        first = {car.profile.driver: car.starting_compound for car in plans[0].cars}
        second = {car.profile.driver: car.starting_compound for car in plans[1].cars}
        for driver in self.by_team["Ferrari"]:
            self.assertEqual(first[driver], "Soft")
            self.assertEqual(second[driver], "Medium")

    def test_missing_ai_driver_decision_is_rejected(self):
        def incomplete(gp, team, drivers, race_laps, seed):
            result = dict(self.ai_policy(gp, team, drivers, race_laps, seed))
            result.pop(drivers[0])
            return result
        with self.assertRaises(TyreStrategyBindingError):
            bind_tyre_strategies_v284(
                self.payload(), "Ferrari", self.player_choices(), incomplete
            )

    def test_one_slick_compound_is_rejected(self):
        choices = self.player_choices()
        for driver in self.by_team["Ferrari"]:
            choices[OFFICIAL_GPS[0]][driver]["pit_stops"][0]["compound"] = "Soft"
        with self.assertRaises(TyreStrategyBindingError):
            bind_tyre_strategies_v284(
                self.payload(), "Ferrari", choices, self.ai_policy
            )

    def test_no_pit_lap_is_invented_when_strategy_is_missing(self):
        choices = self.player_choices()
        choices[OFFICIAL_GPS[0]][self.by_team["Ferrari"][0]]["pit_stops"] = []
        with self.assertRaises(TyreStrategyBindingError):
            bind_tyre_strategies_v284(
                self.payload(), "Ferrari", choices, self.ai_policy
            )

    def test_race_lap_count_uses_v272_when_omitted(self):
        payload = self.payload()
        payload["rounds"][0].pop("race_laps", None)
        plans, _ = bind_tyre_strategies_v284(
            payload, "Ferrari", self.player_choices(), self.ai_policy
        )
        self.assertEqual(plans[0].config.race_laps,
                         get_official_race_distance_v272(OFFICIAL_GPS[0])["race_laps"])


if __name__ == "__main__":
    unittest.main()
