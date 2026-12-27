"""V275 — explicit race-fuel planning and application to V103 round plans."""
from __future__ import annotations
from dataclasses import replace
from typing import Any, Mapping, Sequence
from f1_season_plan_builder_v117 import build_season_plans_v117
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V274.race_fuel_planner_v274 import plan_explicit_race_fuel_v274
VERSION = "V275"

def apply_race_fuel_to_plans_v275(plans: Sequence[Any], fuel_rounds: Any) -> tuple:
    """Apply explicit per-driver/per-lap fuel inputs to already-built GP plans."""
    plans = tuple(plans)
    if len(plans) != len(OFFICIAL_GPS) or tuple(p.gp for p in plans) != OFFICIAL_GPS:
        raise ValueError("V275 requires the complete validated 18-GP calendar in official order")
    if not isinstance(fuel_rounds, list) or len(fuel_rounds) != len(OFFICIAL_GPS):
        raise ValueError("V275 requires explicit race-fuel inputs for all 18 Grand Prix")
    output = []
    for gp, plan, round_input in zip(OFFICIAL_GPS, plans, fuel_rounds):
        if not isinstance(round_input, dict) or round_input.get("gp") != gp:
            raise ValueError(f"V275 race-fuel round order mismatch; expected {gp!r}")
        reserves, schedules = round_input.get("reserve_kg_by_driver"), round_input.get("engine_mode_by_driver_lap")
        if not isinstance(reserves, Mapping) or not isinstance(schedules, Mapping):
            raise ValueError(f"V275 {gp} requires reserve and engine-mode mappings")
        drivers = {car.profile.driver for car in plan.cars}
        if set(reserves) != drivers or set(schedules) != drivers:
            raise ValueError(f"V275 {gp} must provide fuel inputs for all 18 drivers exactly once")
        cars_by_driver = {car.profile.driver: car for car in plan.cars}
        mode_by_car_lap, fuelled_cars = {}, []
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
            fuel = plan_explicit_race_fuel_v274(plan.config, engine_mode_by_lap=schedule, reserve_kg=reserves[driver])
            fuelled_cars.append(replace(car, initial_fuel_kg=fuel["initial_fuel_kg"]))
        configured = replace(plan.config, engine_mode_by_car_lap=mode_by_car_lap)
        output.append(replace(plan, cars=tuple(fuelled_cars), config=configured))
    return tuple(output)

def build_season_plans_with_race_fuel_v275(payload: Any) -> tuple:
    """Build the unchanged V117 season, then specialize fuel/config per GP."""
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ValueError("V275 unsupported season fuel input schema")
    return apply_race_fuel_to_plans_v275(build_season_plans_v117(payload.get("season")), payload.get("race_fuel"))

__all__ = ["apply_race_fuel_to_plans_v275", "build_season_plans_with_race_fuel_v275"]
