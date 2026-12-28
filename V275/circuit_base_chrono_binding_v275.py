"""V275 — bind the neutral V132 circuit chrono to every V117 race plan.

V132 supplies one source-backed base chrono per official Grand Prix. V92
continues to apply the frozen V120 engine/chassis gain exactly once downstream.
No physical vehicle specification or driver-to-seconds coefficient is invented.
"""
from __future__ import annotations

from dataclasses import replace
from functools import lru_cache
import math
from typing import Any, Sequence

from V114.f1_new_game_setup_v114 import OFFICIAL_GPS, OFFICIAL_TEAMS
from V132.f1_detailed_portion_chrono_v132 import build_detailed_base_chrono_matrix_v132

VERSION = "V275"


@lru_cache(maxsize=1)
def _base_chrono_items() -> tuple[tuple[str, float], ...]:
    rows = build_detailed_base_chrono_matrix_v132()
    if tuple(row.get("gp") for row in rows) != OFFICIAL_GPS:
        raise ValueError("V275 requires the exact official 18-GP chrono order")
    result = []
    for row in rows:
        value = row.get("base_chrono_s")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"V275 invalid neutral base chrono for {row.get('gp')}")
        if row.get("scope") != "neutral_circuit_base_only_no_team_setup_or_driver_effects":
            raise ValueError(f"V275 unexpected chrono scope for {row.get('gp')}")
        result.append((row["gp"], float(value)))
    if len(result) != 18:
        raise ValueError("V275 requires exactly 18 neutral circuit chronos")
    return tuple(result)


def build_circuit_base_chrono_by_gp_v275() -> dict[str, float]:
    """Return all 18 neutral circuit chronos, in the official calendar."""
    return dict(_base_chrono_items())


def bind_circuit_base_chrono_to_cars_v275(
    cars: Sequence[Any], gp: str, base_chrono_s: float,
) -> tuple[Any, ...]:
    """Copy the 18-car grid with this GP's neutral base chrono on every car."""
    if gp not in OFFICIAL_GPS:
        raise ValueError("V275 unknown Grand Prix")
    if isinstance(base_chrono_s, bool) or not isinstance(base_chrono_s, (int, float)) or not math.isfinite(base_chrono_s) or base_chrono_s <= 0:
        raise ValueError("V275 requires a positive finite neutral circuit chrono")
    grid = tuple(cars)
    if len(grid) != 18 or len({car.car_id for car in grid}) != 18:
        raise ValueError("V275 requires exactly 18 uniquely identified cars")
    if {car.profile.team for car in grid} != set(OFFICIAL_TEAMS):
        raise ValueError("V275 requires all six official teams")
    prepared = tuple(replace(car, base_lap_time_s=float(base_chrono_s)) for car in grid)
    if any(car.base_lap_time_s != float(base_chrono_s) for car in prepared):
        raise ValueError("V275 failed to bind the circuit base chrono")
    return prepared


__all__ = [
    "VERSION", "build_circuit_base_chrono_by_gp_v275",
    "bind_circuit_base_chrono_to_cars_v275",
]
