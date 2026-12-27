"""V274 — per-car race fuel requirement using the exact V91/V40 burn model.

All race laps, engine modes and reserve mass must be supplied explicitly.
This planner does not choose race distance, a fuel reserve policy or defaults.
"""
from __future__ import annotations

import math
from collections import Counter
from typing import Any, Mapping

from f1_integrated_race_engine_v91 import ENGINE_MODES, _expected_fuel_burn

VERSION = "V274"


def plan_explicit_race_fuel_v274(
    race_config: Any,
    *,
    engine_mode_by_lap: Mapping[int, str],
    reserve_kg: float,
) -> dict[str, Any]:
    """Sum V91/V40 expected burn for one car and one GP plus explicit reserve."""
    laps = getattr(race_config, "race_laps", None)
    if type(laps) is not int or not 3 <= laps <= 200:
        raise ValueError("V274 race_laps must be an explicit integer from 3 to 200")
    if not isinstance(engine_mode_by_lap, Mapping):
        raise ValueError("V274 requires an explicit engine mode for every race lap")
    if set(engine_mode_by_lap) != set(range(1, laps + 1)):
        raise ValueError("V274 engine mode schedule must cover every race lap exactly once")
    if any(not isinstance(mode, str) or mode not in ENGINE_MODES for mode in engine_mode_by_lap.values()):
        raise ValueError("V274 engine mode must be Economy, Normal or Performance")
    if (isinstance(reserve_kg, bool) or not isinstance(reserve_kg, (int, float))
            or not math.isfinite(reserve_kg) or reserve_kg < 0):
        raise ValueError("V274 reserve_kg must be an explicit finite non-negative mass")

    burn_by_lap = []
    safety_car_laps = tuple(getattr(race_config, "safety_car_laps", ()))
    if any(type(lap) is not int or not 1 <= lap <= laps for lap in safety_car_laps):
        raise ValueError("V274 safety-car lap schedule contains an invalid lap")
    for lap in range(1, laps + 1):
        burn = float(_expected_fuel_burn(
            race_config, engine_mode_by_lap[lap], safety_car=lap in safety_car_laps,
        ))
        if not math.isfinite(burn) or burn <= 0:
            raise ValueError(f"V274 invalid V40 fuel consumption on lap {lap}")
        burn_by_lap.append(burn)

    consumption = math.fsum(burn_by_lap)
    reserve = float(reserve_kg)
    counts = Counter(engine_mode_by_lap.values())
    return {
        "version": VERSION,
        "race_laps": laps,
        "engine_mode_lap_counts": dict(sorted(counts.items())),
        "safety_car_lap_count": len(safety_car_laps),
        "predicted_race_consumption_kg": round(consumption, 6),
        "explicit_reserve_kg": round(reserve, 6),
        "initial_fuel_kg": round(consumption + reserve, 6),
        "fuel_model_source": "V91 _expected_fuel_burn / V40 PhysicsConfig",
        "reserve_policy": "caller_supplied_no_automatic_margin",
        "v117_integration_status": "calculation_available_not_integrated",
        "race_simulation_started": False,
    }


__all__ = ["plan_explicit_race_fuel_v274"]
