"""V279 — apply the simple two-lap-reserve fuel rule to all 18 GP plans."""
from __future__ import annotations
from dataclasses import replace
from typing import Any, Sequence
from V114.f1_new_game_setup_v114 import OFFICIAL_GPS
from V279.simple_fuel_rules_v279 import plan_race_fuel_v279
VERSION = "V279"

def apply_simple_race_fuel_v279(plans: Sequence[Any]) -> tuple:
    plans = tuple(plans)
    if len(plans) != 18 or tuple(plan.gp for plan in plans) != OFFICIAL_GPS:
        raise ValueError("V279 requires all 18 official Grand Prix in their validated order")
    output = []
    for plan in plans:
        fuel = plan_race_fuel_v279(plan.config)
        drivers = {car.profile.driver for car in plan.cars}
        car_ids = [car.car_id for car in plan.cars]
        if len(plan.cars) != 18 or len(drivers) != 18:
            raise ValueError(f"V279 {plan.gp} must contain exactly 18 distinct drivers")
        if any(not isinstance(car_id, str) or not car_id.strip() for car_id in car_ids):
            raise ValueError(f"V279 {plan.gp} requires a non-empty car_id for every car")
        if len(set(car_ids)) != 18:
            raise ValueError(f"V279 {plan.gp} must contain exactly 18 distinct car_id values")
        fuelled_cars = tuple(replace(car, initial_fuel_kg=fuel["initial_fuel_kg"]) for car in plan.cars)
        output.append(replace(plan, cars=fuelled_cars))
    return tuple(output)

__all__ = ["VERSION", "apply_simple_race_fuel_v279"]
