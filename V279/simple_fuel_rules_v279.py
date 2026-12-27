"""V279 — simple, conservative fuel calculations for race and qualifying."""
from __future__ import annotations
import math
from typing import Any
from f1_integrated_race_engine_v91 import ENGINE_MODES, _expected_fuel_burn
VERSION = "V279"
WORST_CASE_ENGINE_MODE = max(ENGINE_MODES, key=ENGINE_MODES.__getitem__)
RACE_RESERVE_LAPS = 2

def _validate_laps(value: Any, label: str, *, minimum: int = 1, maximum: int = 200) -> int:
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f"{label} must be an integer from {minimum} to {maximum}")
    return value

def theoretical_fuel_per_lap_kg(race_config: Any) -> float:
    burn = float(_expected_fuel_burn(race_config, WORST_CASE_ENGINE_MODE))
    if not math.isfinite(burn) or burn <= 0:
        raise ValueError("V279 theoretical fuel consumption must be positive and finite")
    return burn

def plan_race_fuel_v279(race_config: Any) -> dict[str, Any]:
    laps = _validate_laps(getattr(race_config, "race_laps", None), "race_laps", minimum=3)
    burn = theoretical_fuel_per_lap_kg(race_config)
    reserve = RACE_RESERVE_LAPS * burn
    consumption = laps * burn
    return {
        "version": VERSION, "race_laps": laps,
        "theoretical_burn_per_lap_kg": round(burn, 6),
        "planned_race_consumption_kg": round(consumption, 6),
        "reserve_laps": RACE_RESERVE_LAPS, "reserve_kg": round(reserve, 6),
        "initial_fuel_kg": round(consumption + reserve, 6),
        "calculation": "(race_laps + 2) * maximum_theoretical_fuel_burn_per_lap",
        "safety_car_policy": "not_needed_for_starting_fuel; any real Safety Car fuel saving increases the remaining margin",
    }

def plan_qualifying_fuel_v279(race_config: Any, qualifying_laps: int) -> dict[str, Any]:
    laps = _validate_laps(qualifying_laps, "qualifying_laps", maximum=30)
    burn = theoretical_fuel_per_lap_kg(race_config)
    return {
        "version": VERSION, "qualifying_laps": laps,
        "theoretical_burn_per_lap_kg": round(burn, 6),
        "initial_fuel_kg": round(laps * burn, 6), "reserve_laps": 0,
        "calculation": "qualifying_laps * maximum_theoretical_fuel_burn_per_lap",
    }

__all__ = ["VERSION", "WORST_CASE_ENGINE_MODE", "RACE_RESERVE_LAPS",
           "theoretical_fuel_per_lap_kg", "plan_race_fuel_v279", "plan_qualifying_fuel_v279"]
