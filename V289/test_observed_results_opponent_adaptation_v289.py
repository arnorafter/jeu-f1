import unittest
from dataclasses import replace

from test_f1_safety_car_season_v103 import official_cars, gp_plan
from V103.f1_safety_car_season_v103 import (
    run_safety_car_season_v103, simulate_classified_safety_car_race_v103,
)
from V288.opponent_tyre_difficulty_v288 import build_opponent_tyre_strategy_provider_v288
from V289.observed_results_opponent_adaptation_v289 import (
    adapt_rival_tyre_plan_v289, build_observed_results_plan_adjuster_v289,
    observed_team_ranks_v289,
)
from V114.f1_new_game_setup_v114 import OFFICIAL_TEAMS


class ObservedResultsAdaptationV289Tests(unittest.TestCase):
    def setUp(self):
        self.cars = official_cars()
        self.player_team = OFFICIAL_TEAMS[0]
        self.plan = gp_plan("Monza", self.cars)
        self.provider, _ = build_opponent_tyre_strategy_provider_v288(
            self.player_team, "normal"
        )
        self.completed = simulate_classified_safety_car_race_v103(
            self.cars, gp_plan("Abu Dhabi", self.cars).config,
            "Abu Dhabi", None,
        ).classified

    def test_team_ranks_are_derived_only_from_completed_classification_points(self):
        ranks = observed_team_ranks_v289((self.completed,))
        self.assertEqual(set(ranks), set(OFFICIAL_TEAMS))
        self.assertTrue(all(1 <= rank <= 6 for rank in ranks.values()))
        self.assertEqual(min(ranks.values()), 1)
        self.assertLessEqual(max(ranks.values()), 6)

    def test_next_round_adaptation_preserves_player_and_rival_sporting_choices(self):
        player_ids = {
            car.car_id for car in self.plan.cars
            if car.profile.team == self.player_team
        }
        original_player_pits = tuple(
            stop for stop in self.plan.config.pit_plans if stop.car_id in player_ids
        )
        adjusted, report = adapt_rival_tyre_plan_v289(
            self.plan, (self.completed,), self.player_team, self.provider, seed=77
        )
        self.assertEqual(report["status"], "adapted_from_completed_results")
        self.assertEqual(report["completed_rounds_used"], 1)
        self.assertTrue(report["player_strategy_preserved"])
        self.assertTrue(report["rival_compounds_and_stop_counts_preserved"])
        self.assertFalse(report["future_results_used"])
        self.assertFalse(report["hidden_player_setup_or_optima_read"])
        self.assertEqual(
            tuple(stop for stop in adjusted.config.pit_plans if stop.car_id in player_ids),
            original_player_pits,
        )
        self.assertEqual(adjusted.config.pit_lane_loss_s, self.plan.config.pit_lane_loss_s)
        self.assertEqual(adjusted.config.weather, self.plan.config.weather)
        self.assertEqual(adjusted.config.race_laps, self.plan.config.race_laps)
        timing_changed = False
        for team in OFFICIAL_TEAMS:
            if team == self.player_team:
                continue
            names = tuple(
                car.profile.driver for car in self.plan.cars
                if car.profile.team == team
            )
            expected = self.provider("Monza", team, names, self.plan.config.race_laps, 78)
            for driver in names:
                car_id = next(
                    car.car_id for car in self.plan.cars
                    if car.profile.driver == driver
                )
                actual_laps = [
                    stop.lap for stop in adjusted.config.pit_plans
                    if stop.car_id == car_id
                ]
                expected_laps = [
                    stop["lap"] for stop in expected[driver]["pit_stops"]
                ]
                self.assertEqual(len(actual_laps), len(expected_laps))
                if report["pit_lap_offsets"][team] != 0:
                    timing_changed = timing_changed or actual_laps != expected_laps
        self.assertTrue(timing_changed, "observed standings must alter at least one rival pit window")

    def test_adaptation_builds_valid_rival_plans_for_all_18_official_grands_prix(self):
        from V272.official_race_distance_reference_v272 import get_official_race_distance_v272
        from V114.f1_new_game_setup_v114 import OFFICIAL_GPS

        for gp in OFFICIAL_GPS:
            laps = get_official_race_distance_v272(gp)["race_laps"]
            plan = replace(
                self.plan,
                gp=gp,
                config=replace(self.plan.config, race_laps=laps),
            )
            adjusted, report = adapt_rival_tyre_plan_v289(
                plan, (self.completed,), self.player_team, self.provider, seed=91
            )
            self.assertEqual(adjusted.gp, gp)
            self.assertEqual(report["status"], "adapted_from_completed_results")
            self.assertEqual(len(adjusted.cars), 18)
            self.assertEqual(len(adjusted.config.pit_plans), 18 + sum(
                max(0, len(self.provider(
                    gp, team,
                    tuple(car.profile.driver for car in plan.cars if car.profile.team == team),
                    laps, 92
                )[driver]["pit_stops"]) - 1)
                for team in OFFICIAL_TEAMS if team != self.player_team
                for driver in tuple(car.profile.driver for car in plan.cars if car.profile.team == team)
            ))

    def test_v289_callback_adapts_second_round_from_first_real_classification(self):
        adjuster, reports = build_observed_results_plan_adjuster_v289(
            self.player_team, self.provider, seed=121
        )
        result = run_safety_car_season_v103(
            (gp_plan("Abu Dhabi", self.cars), gp_plan("Monza", self.cars)),
            plan_adjuster=adjuster,
        )
        self.assertEqual(result.championship.completed_grands_prix, 2)
        self.assertEqual([item["status"] for item in reports], [
            "no_prior_completed_results",
            "adapted_from_completed_results",
        ])
        self.assertEqual(reports[1]["completed_rounds_used"], 1)
        self.assertFalse(reports[1]["future_results_used"])

    def test_no_completed_race_keeps_first_round_strategy_unchanged(self):
        adjusted, report = adapt_rival_tyre_plan_v289(
            self.plan, (), self.player_team, self.provider
        )
        self.assertIs(adjusted, self.plan)
        self.assertEqual(report["status"], "no_prior_completed_results")
        self.assertEqual(report["completed_rounds_used"], 0)

    def test_rejects_incomplete_or_duplicate_classification_evidence(self):
        malformed = replace(
            self.completed,
            classification=self.completed.classification[:-1],
        )
        with self.assertRaisesRegex(ValueError, "18 unique"):
            observed_team_ranks_v289((malformed,))


if __name__ == "__main__":
    unittest.main()
