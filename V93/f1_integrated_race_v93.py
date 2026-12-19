"""V93 — executable bridge: frozen V92 vehicle potential into V91 race simulation."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Sequence
from f1_integrated_race_engine_v91 import RaceCarV91, RaceConfigV91, RaceResultV91, simulate_integrated_race_v91
from f1_vehicle_potential_v92 import VehiclePotentialV92, prepare_grid_v92
from f1_tyre_strategy_v94 import DryStrategyValidationV94, validate_dry_strategy_v94

@dataclass(frozen=True)
class IntegratedRaceV93:
    gp: str
    result: RaceResultV91
    vehicle_potentials: tuple[VehiclePotentialV92,...]
    tyre_allocation: DryStrategyValidationV94

def simulate_integrated_race_v93(cars: Sequence[RaceCarV91], config: RaceConfigV91, gp: str) -> IntegratedRaceV93:
    """Validate the frozen dry tyre allocation, apply V92, then run V91 physics."""
    tyre_allocation = validate_dry_strategy_v94(cars, config)
    prepared=prepare_grid_v92(cars,gp)
    result=simulate_integrated_race_v91(prepared.cars,config)
    return IntegratedRaceV93(gp,result,prepared.potentials,tyre_allocation)

__all__=["IntegratedRaceV93","simulate_integrated_race_v93"]
