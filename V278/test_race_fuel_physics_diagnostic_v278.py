import inspect
import unittest

from f1_integrated_physics_v41 import simulate_integrated_lap
from f1_integrated_race_engine_v91 import _expected_fuel_burn
from f1_safety_car_season_v103 import simulate_classified_safety_car_race_v103
from V275.race_fuel_season_integration_v275 import build_season_plans_with_race_fuel_v275
from V275.test_race_fuel_season_integration_v275 import V275PerGrandPrixFuelIntegrationTests


class V278FuelPhysicsDiagnosticTests(unittest.TestCase):
    def test_print_exact_live_fuel_formula_and_mode_deltas(self):
        plan = build_season_plans_with_race_fuel_v275(
            V275PerGrandPrixFuelIntegrationTests()._payload()
        )[0]
        live = simulate_classified_safety_car_race_v103(
            plan.cars, plan.config, plan.gp, plan.safety_car_plan,
            plan.historical_reference,
        )
        car = plan.cars[0]
        ledger = live.classified.race.result.physics_ledger
        decisions = live.classified.race.result.decisions
        for lap in (1, 2, 3, 4, 5):
            entry = next(x for x in ledger if x.car_id == car.car_id and x.lap == lap)
            decision = next(x for x in decisions if x.car_id == car.car_id and x.lap == lap)
            mode = plan.config.engine_mode_by_car_lap[(car.car_id, lap)]
            print({
                "lap": lap, "engine_mode": mode, "driver_mode": decision.driving_mode,
                "actual_burn": round(entry.fuel_before_kg-entry.fuel_after_kg, 9),
                "planner_burn": round(_expected_fuel_burn(plan.config, mode), 9),
            })
        print("SIMULATE_INTEGRATED_LAP_SOURCE_BEGIN")
        print(inspect.getsource(simulate_integrated_lap))
        print("SIMULATE_INTEGRATED_LAP_SOURCE_END")
