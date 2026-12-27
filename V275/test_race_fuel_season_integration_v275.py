import unittest

from f1_simplified_engine_inputs_v116 import load_driver_profiles_v116
from fixtures_v117 import synthetic_complete_input
from V117.f1_season_plan_builder_v117 import build_season_plans_v117
from V275.race_fuel_season_integration_v275 import build_season_plans_with_race_fuel_v275


class V275PerGrandPrixFuelIntegrationTests(unittest.TestCase):
    def _payload(self):
        season = synthetic_complete_input()
        profiles = load_driver_profiles_v116()
        fuel_rounds = []
        for round_index, round_input in enumerate(season["rounds"]):
            fuel_rounds.append({
                "gp": round_input["gp"],
                "reserve_kg_by_driver": {
                    profile.driver: float(round_index + 1) for profile in profiles
                },
                "engine_mode_by_driver_lap": {
                    profile.driver: {
                        lap: ("Economy" if lap % 2 else "Normal")
                        for lap in range(1, round_input["race_laps"] + 1)
                    }
                    for profile in profiles
                },
            })
        return {"schema_version": 1, "season": season, "race_fuel": fuel_rounds}

    def test_builds_distinct_per_gp_fuel_and_installs_same_engine_schedule(self):
        payload = self._payload()
        base = build_season_plans_v117(payload["season"])
        plans = build_season_plans_with_race_fuel_v275(payload)
        self.assertEqual(len(plans), 18)
        self.assertEqual(tuple(plan.gp for plan in plans), tuple(plan.gp for plan in base))
        driver = plans[0].cars[0].profile.driver
        base_car = next(car for car in base[0].cars if car.profile.driver == driver)
        first_car = next(car for car in plans[0].cars if car.profile.driver == driver)
        second_car = next(car for car in plans[1].cars if car.profile.driver == driver)
        self.assertNotEqual(first_car.initial_fuel_kg, second_car.initial_fuel_kg)
        self.assertEqual(base_car.initial_fuel_kg, 110.0)
        self.assertEqual(first_car.base_lap_time_s, base_car.base_lap_time_s)
        self.assertEqual(first_car.profile, base_car.profile)
        self.assertEqual(len(plans[0].config.engine_mode_by_car_lap), 18 * 5)
        for plan in plans:
            for car in plan.cars:
                for lap in range(1, plan.config.race_laps + 1):
                    self.assertIn((car.car_id, lap), plan.config.engine_mode_by_car_lap)
                    self.assertIn(plan.config.engine_mode_by_car_lap[(car.car_id, lap)], ("Economy", "Normal", "Performance"))


    def test_live_race_consumption_uses_the_same_per_lap_engine_modes(self):
        from f1_integrated_race_engine_v91 import _expected_fuel_burn
        from f1_safety_car_season_v103 import simulate_classified_safety_car_race_v103
        plan = build_season_plans_with_race_fuel_v275(self._payload())[0]
        live = simulate_classified_safety_car_race_v103(
            plan.cars, plan.config, plan.gp, plan.safety_car_plan,
            plan.historical_reference,
        )
        ledger = live.classified.race.result.physics_ledger
        car = plan.cars[0]
        self.assertEqual(len(ledger), plan.config.race_laps * len(plan.cars))
        for lap in range(1, plan.config.race_laps + 1):
            entry = next(item for item in ledger if item.car_id == car.car_id and item.lap == lap)
            mode = plan.config.engine_mode_by_car_lap[(car.car_id, lap)]
            self.assertEqual(entry.safety_car, lap in plan.config.safety_car_laps)
            expected = _expected_fuel_burn(
                plan.config, mode, safety_car=entry.safety_car,
            )
            self.assertAlmostEqual(
                entry.fuel_before_kg - entry.fuel_after_kg, expected, places=6,
            )

    def test_initial_fuel_forecast_includes_safety_car_reduction(self):
        from f1_integrated_race_engine_v91 import _expected_fuel_burn
        from V274.race_fuel_planner_v274 import plan_explicit_race_fuel_v274
        plan = build_season_plans_with_race_fuel_v275(self._payload())[0]
        self.assertTrue(plan.config.safety_car_laps)
        schedule = {
            lap: "Normal"
            for lap in range(1, plan.config.race_laps + 1)
        }
        forecast = plan_explicit_race_fuel_v274(
            plan.config, engine_mode_by_lap=schedule, reserve_kg=1.0,
        )
        expected = sum(
            _expected_fuel_burn(
                plan.config, "Normal",
                safety_car=lap in plan.config.safety_car_laps,
            )
            for lap in range(1, plan.config.race_laps + 1)
        )
        green_flag_only = sum(
            _expected_fuel_burn(plan.config, "Normal")
            for _ in range(plan.config.race_laps)
        )
        self.assertAlmostEqual(forecast["predicted_race_consumption_kg"], expected, places=6)
        self.assertLess(forecast["predicted_race_consumption_kg"], green_flag_only)
        self.assertEqual(forecast["safety_car_lap_count"], len(plan.config.safety_car_laps))

    def test_rejects_missing_driver_fuel_inputs(self):
        payload = self._payload()
        payload["race_fuel"][0]["reserve_kg_by_driver"].pop(next(iter(payload["race_fuel"][0]["reserve_kg_by_driver"])))
        with self.assertRaisesRegex(ValueError, "all 18 drivers"):
            build_season_plans_with_race_fuel_v275(payload)

    def test_rejects_incomplete_lap_schedule_before_returning_plans(self):
        payload = self._payload()
        driver = next(iter(payload["race_fuel"][0]["engine_mode_by_driver_lap"]))
        payload["race_fuel"][0]["engine_mode_by_driver_lap"][driver].pop(5)
        with self.assertRaisesRegex(ValueError, "cover every lap"):
            build_season_plans_with_race_fuel_v275(payload)

    def test_rejects_missing_grand_prix_fuel_round(self):
        payload = self._payload()
        payload["race_fuel"].pop()
        with self.assertRaisesRegex(ValueError, "all 18 Grand Prix"):
            build_season_plans_with_race_fuel_v275(payload)


if __name__ == "__main__":
    unittest.main()
