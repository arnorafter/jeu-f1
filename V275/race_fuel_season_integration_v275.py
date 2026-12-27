"""V275 — additive per-Grand-Prix race-fuel integration for V117/V103.

The caller supplies each driver's engine mode on every lap and an explicit
reserve for every GP. The same schedule is installed in RaceConfigV91 and
used by the V274 fuel calculator, so planning and race consumption agree.
"""
from __future__ import annotations

from dataclasses import replace
from typing import Any, Mapping

from f1_season_plan_builder_v117 import build_season_plans_v117
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V274.race_fuel_planner_v274 import plan_explicit_race_fuel_v274

VERSION = "V275"


def build_season_plans_with_race_fuel_v275(payload: Any) -> tuple:
    """Build the unchanged V117 season, then specialize fuel/config per GP.

    Input schema:
      {
        "schema_version": 1,
        "season": <complete V117 payload>,
        "race_fuel": [
          {
            "gp": <official GP name>,
            "reserve_kg_by_driver": {<driver>: <explicit non-negative kg>},
            "engine_mode_by_driver_lap": {
              <driver>: {1: "Normal", ..., race_laps: "Economy"}
            }
          }, ... exactly 18 rounds in official order
        ]
      }

    The legacy V117 initial_fuel_kg input remains required by V117's existing
    contract but is replaced for every round; it is never used as race fuel
    by the returned V275 plans.
    """
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ValueError("V275 unsupported season fuel input schema")
    season_payload = payload.get("season")
    plans = build_season_plans_v117(season_payload)
    fuel_rounds = payload.get("race_fuel")
    if not isinstance(fuel_rounds, list) or len(fuel_rounds) != len(OFFICIAL_GPS):
        raise ValueError("V275 requires explicit race-fuel inputs for all 18 Grand Prix")

    output = []
    for gp, plan, round_input in zip(OFFICIAL_GPS, plans, fuel_rounds):
        if not isinstance(round_input, dict) or round_input.get("gp") != gp or plan.gp != gp:
            raise ValueError(f"V275 race-fuel round order mismatch; expected {gp!r}")
        reserves = round_input.get("reserve_kg_by_driver")
        schedules = round_input.get("engine_mode_by_driver_lap")
        if not isinstance(reserves, Mapping) or not isinstance(schedules, Mapping):
            raise ValueError(f"V275 {gp} requires reserve and engine-mode mappings")

        drivers = {car.profile.driver for car in plan.cars}
        if set(reserves) != drivers or set(schedules) != drivers:
            raise ValueError(f"V275 {gp} must provide fuel inputs for all 18 drivers exactly once")

        cars_by_driver = {car.profile.driver: car for car in plan.cars}
        mode_by_car_lap = {}
        fuelled_cars = []
        for driver, car in cars_by_driver.items():
            schedule = schedules[driver]
            if not isinstance(schedule, Mapping):
                raise ValueError(f"V275 {gp} {driver} engine-mode schedule must be a mapping")
            expected_laps = set(range(1, plan.config.race_laps + 1))
            if set(schedule) != expected_laps:
                raise ValueError(f"V275 {gp} {driver} engine-mode schedule must cover every lap exactly once")
            for lap, mode in schedule.items():
                if type(lap) is not int:
                    raise ValueError(f"V275 {gp} {driver} lap keys must be integers")
                mode_by_car_lap[(car.car_id, lap)] = mode

            fuel = plan_explicit_race_fuel_v274(
                plan.config,
                engine_mode_by_lap=schedule,
                reserve_kg=reserves[driver],
            )
            fuelled_cars.append(replace(car, initial_fuel_kg=fuel["initial_fuel_kg"]))

        configured = replace(plan.config, engine_mode_by_car_lap=mode_by_car_lap)
        output.append(replace(plan, cars=tuple(fuelled_cars), config=configured))

    return tuple(output)


__all__ = ["build_season_plans_with_race_fuel_v275"]
