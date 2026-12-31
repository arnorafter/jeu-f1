import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS, load_official_roster_v114
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V285.player_tyre_strategy_draft_v285 import (
    PlayerTyreStrategyDraftError, validate_player_tyre_strategies_v285,
)


class PlayerTyreStrategyDraftV285Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        roster = load_official_roster_v114()
        cls.by_team = {
            team: tuple(row["driver"] for row in roster if row["team"] == team)
            for team in OFFICIAL_TEAMS
        }

    def choices(self):
        return {
            gp: {
                driver: {
                    "starting_compound": "Soft",
                    "pit_stops": [{"lap": 10, "compound": "Hard"}],
                }
                for driver in self.by_team["Ferrari"]
            }
            for gp in OFFICIAL_GPS
        }

    def test_validates_all_54_player_strategies_without_starting_simulation(self):
        result = validate_player_tyre_strategies_v285("Ferrari", self.choices())
        self.assertEqual(result["status"], "validated_not_started")
        self.assertFalse(result["simulation_started"])
        self.assertEqual(result["validated_driver_gp_strategies"], 54)
        self.assertEqual(result["explicit_pit_stops"], 54)
        self.assertTrue(result["all_strategies_use_two_slick_compounds"])
        self.assertFalse(result["ai_strategies_generated"])
        self.assertEqual(len(result["strategies_by_gp"]), 18)

    def test_requires_exactly_all_18_grand_prix(self):
        choices = self.choices()
        choices.pop(OFFICIAL_GPS[-1])
        with self.assertRaisesRegex(PlayerTyreStrategyDraftError, "all 18 Grand Prix"):
            validate_player_tyre_strategies_v285("Ferrari", choices)

    def test_requires_exactly_the_three_drivers_of_selected_team(self):
        choices = self.choices()
        choices[OFFICIAL_GPS[0]].pop(self.by_team["Ferrari"][0])
        with self.assertRaisesRegex(PlayerTyreStrategyDraftError, "exactly the three drivers"):
            validate_player_tyre_strategies_v285("Ferrari", choices)

    def test_rejects_one_compound_only(self):
        choices = self.choices()
        choices[OFFICIAL_GPS[0]][self.by_team["Ferrari"][0]]["pit_stops"][0]["compound"] = "Soft"
        with self.assertRaisesRegex(PlayerTyreStrategyDraftError, "at least two slick compounds"):
            validate_player_tyre_strategies_v285("Ferrari", choices)

    def test_rejects_pit_stop_on_or_after_final_lap(self):
        choices = self.choices()
        gp = OFFICIAL_GPS[0]
        last_lap = get_official_race_distance_v272(gp)["race_laps"]
        choices[gp][self.by_team["Ferrari"][0]]["pit_stops"][0]["lap"] = last_lap
        with self.assertRaisesRegex(PlayerTyreStrategyDraftError, "before the final lap"):
            validate_player_tyre_strategies_v285("Ferrari", choices)

    def test_rejects_more_than_four_race_sets(self):
        choices = self.choices()
        choices[OFFICIAL_GPS[0]][self.by_team["Ferrari"][0]]["pit_stops"] = [
            {"lap": lap, "compound": compound}
            for lap, compound in ((10, "Medium"), (20, "Hard"), (30, "Medium"), (40, "Hard"))
        ]
        with self.assertRaisesRegex(PlayerTyreStrategyDraftError, "exceeds the four-set"):
            validate_player_tyre_strategies_v285("Ferrari", choices)

    def test_rejects_duplicate_stop_laps(self):
        choices = self.choices()
        choices[OFFICIAL_GPS[0]][self.by_team["Ferrari"][0]]["pit_stops"] = [
            {"lap": 10, "compound": "Medium"},
            {"lap": 10, "compound": "Hard"},
        ]
        with self.assertRaisesRegex(PlayerTyreStrategyDraftError, "duplicate pit stops"):
            validate_player_tyre_strategies_v285("Ferrari", choices)


if __name__ == "__main__":
    unittest.main()
