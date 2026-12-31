"""V94 — dry-race tyre allocation guard using the frozen weekend inventory rules.

This module does not choose pit timing, invent degradation thresholds, or change
V91 physics. It validates the supplied race plan against the approved allocation:
6 slick sets per weekend, 2 reserved for practice, hence at most 4 race sets per
driver; at least two slick compounds must be used during the race.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91

SLICK_COMPOUNDS_V94 = ("Soft", "Medium", "Hard")
WEEKEND_SLICK_SETS_V94 = 6
PRACTICE_SLICK_SETS_V94 = 2
RACE_SLICK_SETS_PER_DRIVER_V94 = WEEKEND_SLICK_SETS_V94 - PRACTICE_SLICK_SETS_V94
WEEKEND_INTERMEDIATE_SETS_PER_DRIVER_V94 = 3
WEEKEND_WET_SETS_PER_DRIVER_V94 = 3


@dataclass(frozen=True)
class DriverTyreAllocationV94:
    car_id: str
    driver: str
    race_sets: int
    compounds: tuple[str, ...]
    intermediate_sets_available: int
    wet_sets_available: int


@dataclass(frozen=True)
class DryStrategyValidationV94:
    allocations: tuple[DriverTyreAllocationV94, ...]
    race_sets_available_per_driver: int = RACE_SLICK_SETS_PER_DRIVER_V94
    practice_sets_reserved: int = PRACTICE_SLICK_SETS_V94


def validate_dry_strategy_v94(
    cars: Sequence[RaceCarV91], config: RaceConfigV91
) -> DryStrategyValidationV94:
    """Validate every driver's supplied dry strategy without changing the plan."""
    if len(cars) != 18 or len({car.car_id for car in cars}) != 18:
        raise ValueError("V94 requires exactly 18 cars with unique IDs")
    if not config.require_two_slick_compounds:
        raise ValueError("The frozen two-slick-compound race rule cannot be disabled")

    known_ids = {car.car_id for car in cars}
    plans_by_car: dict[str, list] = {car.car_id: [] for car in cars}
    seen: set[tuple[str, int]] = set()
    for plan in config.pit_plans:
        if plan.car_id not in known_ids:
            raise ValueError(f"V94 pit plan references unknown car: {plan.car_id}")
        if plan.compound not in SLICK_COMPOUNDS_V94:
            raise ValueError(f"V94 unsupported slick compound: {plan.compound}")
        if not 1 <= plan.lap < config.race_laps:
            raise ValueError("V94 pit stop must occur before the final race lap")
        key = (plan.car_id, plan.lap)
        if key in seen:
            raise ValueError(f"V94 duplicate pit plan for {plan.car_id} on lap {plan.lap}")
        seen.add(key)
        plans_by_car[plan.car_id].append(plan)

    allocations = []
    for car in cars:
        plans = sorted(plans_by_car[car.car_id], key=lambda item: item.lap)
        race_sets = 1 + len(plans)
        if race_sets > RACE_SLICK_SETS_PER_DRIVER_V94:
            raise ValueError(
                f"V94 {car.profile.driver} uses {race_sets} race slick sets; "
                f"maximum is {RACE_SLICK_SETS_PER_DRIVER_V94} after reserving practice sets"
            )
        compounds = tuple(sorted({car.starting_compound, *(p.compound for p in plans)}))
        if len(compounds) < 2:
            raise ValueError(
                f"V94 {car.profile.driver} must use at least two slick compounds"
            )
        allocations.append(
            DriverTyreAllocationV94(car.car_id, car.profile.driver, race_sets, compounds,
                WEEKEND_INTERMEDIATE_SETS_PER_DRIVER_V94, WEEKEND_WET_SETS_PER_DRIVER_V94)
        )

    return DryStrategyValidationV94(tuple(allocations))


__all__ = [
    "DriverTyreAllocationV94",
    "DryStrategyValidationV94",
    "validate_dry_strategy_v94",
    "WEEKEND_SLICK_SETS_V94",
    "PRACTICE_SLICK_SETS_V94",
    "RACE_SLICK_SETS_PER_DRIVER_V94",
    "WEEKEND_INTERMEDIATE_SETS_PER_DRIVER_V94",
    "WEEKEND_WET_SETS_PER_DRIVER_V94",
]
