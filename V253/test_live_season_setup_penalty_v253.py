from __future__ import annotations

import unittest
from dataclasses import replace

from V103.test_f1_safety_car_season_v103 import official_cars, gp_plan
from V103.f1_safety_car_season_v103 import run_safety_car_season_v103
from V237.setup_penalty_engine_v237 import PARAMETER_ORDER
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V253.live_season_setup_penalty_v253 import (
    LiveSeasonSetupError, prepare_grand_prix_plan_v253,
    prepare_season_plans_v253,
)


def setups_for(cars):
    return {
        car.profile.driver: {parameter: 50 for parameter in PARAMETER_ORDER}
        for car in cars
    }


class LiveSeasonSetupPenaltyV253Tests(unittest.TestCase):
    def test_setup_penalty_is_applied_in_the_actual_v103_v91_race_path(self):
        cars = official_cars()
        original_plan = gp_plan("Abu Dhabi", cars, False)
        base = run_safety_car_season_v103((original_plan,))
        prepared_plan = prepare_grand_prix_plan_v253(
            original_plan, setups_for(cars),
        )
        self.assertTrue(prepared_plan.config.require_setup_penalty)
        self.assertTrue(all(c.setup_penalty_seconds_per_lap is not None for c in prepared_plan.cars))
        raced = run_safety_car_season_v103((prepared_plan,))
        driver = cars[0].profile.driver
        car_id = cars[0].car_id
        penalty = prepared_plan.cars[0].setup_penalty_seconds_per_lap
        self.assertGreater(penalty, 0)
        base_row = next(x for x in base.classified_races[0].race.result.lap_standings
                        if x.lap == 1 and x.car_id == car_id)
        race_row = next(x for x in raced.classified_races[0].race.result.lap_standings
                        if x.lap == 1 and x.car_id == car_id)
        self.assertAlmostEqual(race_row.last_lap_s - base_row.last_lap_s, penalty, places=3)
        self.assertAlmostEqual(race_row.elapsed_s - base_row.elapsed_s, penalty, places=3)

    def test_v103_blocks_a_race_when_any_required_setup_penalty_is_missing(self):
        cars = official_cars()
        plan = prepare_grand_prix_plan_v253(gp_plan("Abu Dhabi", cars), setups_for(cars))
        incomplete = list(plan.cars)
        incomplete[0] = replace(incomplete[0], setup_penalty_seconds_per_lap=None)
        bad_plan = replace(plan, cars=tuple(incomplete))
        with self.assertRaisesRegex(ValueError, "required for every car"):
            run_safety_car_season_v103((bad_plan,))

    def test_requires_exactly_18_driver_setups(self):
        cars = official_cars()
        setups = setups_for(cars)
        setups.pop(cars[-1].profile.driver)
        with self.assertRaisesRegex(LiveSeasonSetupError, "every driver"):
            prepare_grand_prix_plan_v253(gp_plan("Abu Dhabi", cars), setups)

    def test_weather_and_season_are_fail_closed(self):
        cars = official_cars()
        plan = gp_plan("Abu Dhabi", cars)
        with self.assertRaisesRegex(LiveSeasonSetupError, "dry-only"):
            prepare_grand_prix_plan_v253(plan, setups_for(cars), weather="WET")
        with self.assertRaisesRegex(LiveSeasonSetupError, "season"):
            prepare_grand_prix_plan_v253(plan, setups_for(cars), season=2028)

    def test_formation_lap_does_not_consume_race_setup_penalty(self):
        from f1_integrated_race_engine_v91 import simulate_integrated_race_v91
        cars = official_cars()
        penalized = tuple(replace(c, setup_penalty_seconds_per_lap=0.25) for c in cars)
        from f1_race_physics_v40 import CircuitProfile
        from f1_integrated_race_engine_v91 import RaceConfigV91
        cfg = RaceConfigV91(
            race_laps=1, circuit=CircuitProfile("Formation test", 5.0),
            formation_lap=True, require_two_slick_compounds=False,
            require_setup_penalty=False,
        )
        plain = simulate_integrated_race_v91(cars, cfg)
        with_penalty = simulate_integrated_race_v91(penalized, replace(cfg, require_setup_penalty=True))
        self.assertEqual(plain.final_standings, with_penalty.final_standings)


    def test_season_adapter_prepares_all_18_rounds_in_official_order(self):
        cars = official_cars()
        plans = tuple(gp_plan(gp, cars) for gp in OFFICIAL_GPS)
        setups = {gp: setups_for(cars) for gp in OFFICIAL_GPS}
        prepared = prepare_season_plans_v253(plans, setups)
        self.assertEqual(tuple(plan.gp for plan in prepared), OFFICIAL_GPS)
        self.assertEqual(len(prepared), 18)
        for plan in prepared:
            self.assertTrue(plan.config.require_setup_penalty)
            self.assertEqual(len(plan.cars), 18)
            self.assertTrue(all(
                car.setup_penalty_seconds_per_lap is not None
                for car in plan.cars
            ))

    def test_season_adapter_rejects_missing_round_before_preparation(self):
        cars = official_cars()
        plans = tuple(gp_plan(gp, cars) for gp in OFFICIAL_GPS[:-1])
        setups = {gp: setups_for(cars) for gp in OFFICIAL_GPS}
        with self.assertRaisesRegex(LiveSeasonSetupError, "complete official 18-GP order"):
            prepare_season_plans_v253(plans, setups)

    def test_season_adapter_rejects_missing_driver_setup_in_any_round(self):
        cars = official_cars()
        plans = tuple(gp_plan(gp, cars) for gp in OFFICIAL_GPS)
        setups = {gp: setups_for(cars) for gp in OFFICIAL_GPS}
        setups[OFFICIAL_GPS[-1]].pop(cars[-1].profile.driver)
        with self.assertRaisesRegex(LiveSeasonSetupError, "every driver"):
            prepare_season_plans_v253(plans, setups)

    def test_season_adapter_rejects_incomplete_weather_map(self):
        cars = official_cars()
        plans = tuple(gp_plan(gp, cars) for gp in OFFICIAL_GPS)
        setups = {gp: setups_for(cars) for gp in OFFICIAL_GPS}
        weather = {gp: "DRY" for gp in OFFICIAL_GPS[:-1]}
        with self.assertRaisesRegex(LiveSeasonSetupError, "Weather selections"):
            prepare_season_plans_v253(plans, setups, weather_by_gp=weather)


if __name__ == "__main__":
    unittest.main(verbosity=2)
