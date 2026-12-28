"""V282 — inspect the authoritative tactical rating in pinned V51 profiles."""
from __future__ import annotations

from dataclasses import fields, replace
from typing import Any

from V116.f1_simplified_engine_inputs_v116 import load_driver_profiles_v116


def inspect_tactical_rating_source_v282() -> dict[str, Any]:
    """Return field names and coverage only; never rewrite or infer driver ratings."""
    profiles = load_driver_profiles_v116()
    if len(profiles) != 18:
        raise AssertionError("V282 requires the official 18-driver profile set")
    names = tuple(item.name for item in fields(type(profiles[0])))
    candidates = tuple(name for name in names if "tact" in name.lower())
    if any(tuple(item.name for item in fields(type(profile))) != names for profile in profiles):
        raise AssertionError("V282 driver profile schema differs within the official roster")
    return {
        "version": "V282",
        "driver_count": len(profiles),
        "profile_fields": names,
        "tactical_field_candidates": candidates,
        "rating_values": {
            name: tuple(getattr(profile, name) for profile in profiles)
            for name in candidates
        },
        "source": "pinned f1_driver_ai_v51.py / V53 official roster loaded by V116",
        "ratings_modified": False,
    }


__all__ = [
    "inspect_tactical_rating_source_v282", "tactic_fuel_multiplier_v282",
    "adjusted_fuel_burn_v282", "driver_tactics_v282",
    "physics_config_for_tactics_v282", "plan_race_fuel_v282",
    "apply_tactical_fuel_to_plans_v282",
]

import math


def tactic_fuel_multiplier_v282(tactical_rating: Any) -> float:
    """Apply the validated ±1% per rating point around the neutral score 75."""
    if type(tactical_rating) is not int or not 60 <= tactical_rating <= 100:
        raise ValueError("V282 tactical rating must be an integer from 60 to 100")
    return 1.0 + (75 - tactical_rating) / 100.0


def adjusted_fuel_burn_v282(base_burn_kg: Any, tactical_rating: Any) -> float:
    """Scale a positive finite base burn without mutating its source physics config."""
    if (isinstance(base_burn_kg, bool)
            or not isinstance(base_burn_kg, (int, float))
            or not math.isfinite(base_burn_kg) or base_burn_kg <= 0):
        raise ValueError("V282 base fuel burn must be positive and finite")
    return float(base_burn_kg) * tactic_fuel_multiplier_v282(tactical_rating)


from f1_race_physics_v40 import ENGINE_MODES as V40_ENGINE_MODES


def driver_tactics_v282(profile: Any) -> int:
    """Read the exact, CI-confirmed V51 tactics rating without substituting defaults."""
    rating = getattr(profile, "tactics", None)
    tactic_fuel_multiplier_v282(rating)
    return rating


def physics_config_for_tactics_v282(physics_config: Any, tactical_rating: Any) -> Any:
    """Return a per-driver PhysicsConfig with only fuel burn scaled."""
    original_burn = getattr(physics_config, "fuel_burn_kg_per_km", None)
    adjusted = adjusted_fuel_burn_v282(original_burn, tactical_rating)
    configured = replace(physics_config, fuel_burn_kg_per_km=adjusted)
    configured.validate()
    return configured


def plan_race_fuel_v282(race_config: Any, tactical_rating: Any) -> dict[str, Any]:
    """Plan a per-driver race load at Performance consumption plus two reserve laps."""
    laps = getattr(race_config, "race_laps", None)
    if type(laps) is not int or not 3 <= laps <= 200:
        raise ValueError("V282 race_laps must be an integer from 3 to 200")
    physics = race_config.physics_config
    base_burn = (
        physics.fuel_burn_kg_per_km * race_config.circuit.lap_distance_km
        * race_config.circuit.engine_load_index * V40_ENGINE_MODES["Performance"]
        * race_config.weather.wind_factor
    )
    burn = adjusted_fuel_burn_v282(base_burn, tactical_rating)
    reserve = 2 * burn
    return {
        "version": "V282", "race_laps": laps,
        "tactics": tactical_rating, "tactical_multiplier": tactic_fuel_multiplier_v282(tactical_rating),
        "theoretical_burn_per_lap_kg": round(burn, 6),
        "planned_race_consumption_kg": round(laps * burn, 6),
        "reserve_laps": 2, "reserve_kg": round(reserve, 6),
        "initial_fuel_kg": round((laps + 2) * burn, 6),
        "engine_mode": "Performance",
    }


def apply_tactical_fuel_to_plans_v282(plans: Any, missing_drivers: Any = None) -> tuple:
    """Calculate fuel only for named missing inputs; preserve every explicit load."""
    from V114.f1_new_game_setup_v114 import OFFICIAL_GPS

    plans = tuple(plans)
    if len(plans) != 18 or tuple(plan.gp for plan in plans) != OFFICIAL_GPS:
        raise ValueError("V282 requires all 18 official Grand Prix in validated order")
    all_drivers = {car.profile.driver for plan in plans for car in plan.cars}
    if len(all_drivers) != 18:
        raise ValueError("V282 requires the official 18-driver roster exactly once per GP")
    targets = set(all_drivers if missing_drivers is None else missing_drivers)
    if not targets.issubset(all_drivers):
        raise ValueError("V282 missing-fuel driver selection contains an unknown driver")
    output = []
    for plan in plans:
        if len(plan.cars) != 18 or len({car.profile.driver for car in plan.cars}) != 18:
            raise ValueError(f"V282 {plan.gp} must contain 18 distinct drivers")
        cars = []
        for car in plan.cars:
            if car.profile.driver in targets:
                fuel = plan_race_fuel_v282(plan.config, driver_tactics_v282(car.profile))
                cars.append(replace(car, initial_fuel_kg=fuel["initial_fuel_kg"]))
            else:
                cars.append(car)
        output.append(replace(plan, cars=tuple(cars)))
    return tuple(output)
