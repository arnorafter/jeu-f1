import unittest

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS, load_official_roster_v114
from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
from V284.tyre_strategy_binding_v284 import validate_driver_tyre_strategy_v284
from V287.opponent_tyre_strategy_policy_v287 import (
    VERSION, build_opponent_tyre_strategies_v287, build_v287_provider_report,
)


class OpponentTyrePolicyV287Tests(unittest.TestCase):
    def setUp(self):
        roster = load_official_roster_v114()
        self.by_team = {
            team: tuple(row["driver"] for row in roster if row["team"] == team)
            for team in OFFICIAL_TEAMS
        }

    def test_all_five_rival_teams_make_valid_decisions_for_all_18_gps(self):
        player_team = OFFICIAL_TEAMS[0]
        rival_teams = tuple(team for team in OFFICIAL_TEAMS if team != player_team)
        self.assertEqual(len(rival_teams), 5)
        for gp in OFFICIAL_GPS:
            laps = get_official_race_distance_v272(gp)["race_laps"]
            for team in rival_teams:
                drivers = self.by_team[team]
                choices = build_opponent_tyre_strategies_v287(gp, team, drivers, laps, 2027)
                self.assertEqual(set(choices), set(drivers))
                for driver, choice in choices.items():
                    checked = validate_driver_tyre_strategy_v284(gp, driver, choice, laps)
                    self.assertGreaterEqual(
                        len({checked["starting_compound"], *(x["compound"] for x in checked["pit_stops"])}),
                        2,
                    )
                    self.assertTrue(all(1 <= stop["lap"] < laps for stop in checked["pit_stops"]))

    def test_policy_is_deterministic_for_same_public_inputs_and_seed(self):
        gp, team = OFFICIAL_GPS[0], OFFICIAL_TEAMS[0]
        drivers = self.by_team[team]
        laps = get_official_race_distance_v272(gp)["race_laps"]
        first = build_opponent_tyre_strategies_v287(gp, team, drivers, laps, 123)
        second = build_opponent_tyre_strategies_v287(gp, team, drivers, laps, 123)
        self.assertEqual(first, second)
        self.assertNotEqual(first, build_opponent_tyre_strategies_v287(gp, team, drivers, laps, 124))

    def test_rejects_wrong_team_driver_or_invalid_inputs(self):
        gp, team = OFFICIAL_GPS[0], OFFICIAL_TEAMS[0]
        drivers = self.by_team[team]
        laps = get_official_race_distance_v272(gp)["race_laps"]
        with self.assertRaises(ValueError):
            build_opponent_tyre_strategies_v287(gp, team, drivers[:2], laps, 1)
        with self.assertRaises(ValueError):
            build_opponent_tyre_strategies_v287(gp, team, drivers, laps, True)
        with self.assertRaises(ValueError):
            build_opponent_tyre_strategies_v287(gp, team, ("unknown", *drivers[1:]), laps, 1)

    def test_policy_declares_no_weather_wear_or_hidden_optimum_access(self):
        report = build_v287_provider_report()
        self.assertEqual(report["version"], VERSION)
        self.assertFalse(report["weather_used"])
        self.assertFalse(report["hidden_optima_read"])
        self.assertFalse(report["tyre_wear_or_degradation_model"])
        self.assertFalse(report["pit_lane_loss_model"])
        self.assertTrue(report["pit_laps_are_ai_decisions_not_wear_thresholds"])


if __name__ == "__main__":
    unittest.main()
