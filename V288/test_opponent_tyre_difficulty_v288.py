import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS, load_official_roster_v114
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V284.tyre_strategy_binding_v284 import validate_driver_tyre_strategy_v284
from V288.opponent_tyre_difficulty_v288 import (
    DIFFICULTIES, build_opponent_tyre_strategy_provider_v288,
    resolve_opponent_ai_difficulty_v288,
)


class OpponentTyreDifficultyV288Tests(unittest.TestCase):
    def setUp(self):
        roster = load_official_roster_v114()
        self.by_team = {
            team: tuple(row["driver"] for row in roster if row["team"] == team)
            for team in OFFICIAL_TEAMS
        }

    def test_adaptive_resolution_uses_only_selected_player_roster(self):
        for team in OFFICIAL_TEAMS:
            report = resolve_opponent_ai_difficulty_v288(team, "adaptive")
            self.assertIn(report["resolved"], ("easy", "normal", "hard"))
            self.assertEqual(report["requested"], "adaptive")
            self.assertFalse(report["hidden_player_setup_or_race_data_read"])
            self.assertEqual(report["adaptation_source"], "V53 public player-team attributes only")

    def test_explicit_difficulty_overrides_adaptive_resolution(self):
        team = OFFICIAL_TEAMS[0]
        for difficulty in ("easy", "normal", "hard"):
            report = resolve_opponent_ai_difficulty_v288(team, difficulty)
            self.assertEqual(report["resolved"], difficulty)
        with self.assertRaises(ValueError):
            resolve_opponent_ai_difficulty_v288(team, "impossible")

    def test_all_difficulties_produce_valid_deterministic_rival_decisions(self):
        player_team = OFFICIAL_TEAMS[0]
        rival_teams = tuple(team for team in OFFICIAL_TEAMS if team != player_team)
        self.assertEqual(len(rival_teams), 5)
        for difficulty in DIFFICULTIES:
            provider, report = build_opponent_tyre_strategy_provider_v288(
                player_team, difficulty
            )
            for gp in OFFICIAL_GPS:
                laps = get_official_race_distance_v272(gp)["race_laps"]
                for team in rival_teams:
                    drivers = self.by_team[team]
                    first = provider(gp, team, drivers, laps, 2027)
                    second = provider(gp, team, drivers, laps, 2027)
                    self.assertEqual(first, second)
                    self.assertEqual(set(first), set(drivers))
                    for driver, choice in first.items():
                        checked = validate_driver_tyre_strategy_v284(
                            gp, driver, choice, laps
                        )
                        self.assertGreaterEqual(
                            len({checked["starting_compound"], *(
                                stop["compound"] for stop in checked["pit_stops"]
                            )}),
                            2,
                        )
                        self.assertTrue(all(
                            1 <= stop["lap"] < laps
                            for stop in checked["pit_stops"]
                        ))
                        self.assertEqual(
                            len({stop["lap"] for stop in checked["pit_stops"]}),
                            len(checked["pit_stops"]),
                        )
            self.assertEqual(report["version"], "V288")

    def test_higher_difficulty_does_not_change_compounds_or_add_stops(self):
        team = OFFICIAL_TEAMS[0]
        drivers = self.by_team[team]
        gp = OFFICIAL_GPS[0]
        laps = get_official_race_distance_v272(gp)["race_laps"]
        easy, _ = build_opponent_tyre_strategy_provider_v288(team, "easy")
        hard, _ = build_opponent_tyre_strategy_provider_v288(team, "hard")
        easy_choices = easy(gp, OFFICIAL_TEAMS[1], self.by_team[OFFICIAL_TEAMS[1]], laps, 7)
        hard_choices = hard(gp, OFFICIAL_TEAMS[1], self.by_team[OFFICIAL_TEAMS[1]], laps, 7)
        self.assertEqual(set(easy_choices), set(hard_choices))
        timing_changed = False
        for driver in easy_choices:
            self.assertEqual(
                easy_choices[driver]["starting_compound"],
                hard_choices[driver]["starting_compound"],
            )
            self.assertEqual(
                len(easy_choices[driver]["pit_stops"]),
                len(hard_choices[driver]["pit_stops"]),
            )
            self.assertEqual(
                [stop["compound"] for stop in easy_choices[driver]["pit_stops"]],
                [stop["compound"] for stop in hard_choices[driver]["pit_stops"]],
            )
            easy_laps = [stop["lap"] for stop in easy_choices[driver]["pit_stops"]]
            hard_laps = [stop["lap"] for stop in hard_choices[driver]["pit_stops"]]
            self.assertTrue(all(hard_lap >= easy_lap for easy_lap, hard_lap in zip(easy_laps, hard_laps)))
            timing_changed = timing_changed or easy_laps != hard_laps
        self.assertTrue(timing_changed, "easy and hard must produce observably different pit timing")

    def test_invalid_player_team_is_rejected(self):
        with self.assertRaises(ValueError):
            build_opponent_tyre_strategy_provider_v288("Not a team")


if __name__ == "__main__":
    unittest.main()
