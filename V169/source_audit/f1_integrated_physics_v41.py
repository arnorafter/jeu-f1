"""One-call integration of the V40 lap physics and V41 engine component state."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
from f1_race_physics_v40 import (
    CircuitProfile, Weather, LapConditions, PhysicsConfig, TyreState,
    LapResult, simulate_lap,
)
from f1_engine_reliability_v41 import (
    EngineState, EngineLapConditions, EngineWearConfig, EngineLapResult,
    simulate_engine_lap,
)

@dataclass(frozen=True)
class IntegratedLapResult:
    lap: int
    race_physics: LapResult
    engine_physics: EngineLapResult


def simulate_integrated_lap(*, lap: int, circuit: CircuitProfile, weather: Weather,
                            compound: str, tyre_state: TyreState, engine_state: EngineState,
                            fuel_before_kg: float, driver_tire_score: int,
                            tire_conditions: LapConditions = LapConditions(),
                            engine_conditions: Optional[EngineLapConditions] = None,
                            race_config: PhysicsConfig = PhysicsConfig(),
                            engine_config: EngineWearConfig = EngineWearConfig()) -> IntegratedLapResult:
    """Advance tire/fuel and engine-component state for the same race lap.

    Engine mode is shared between both systems. Engine load defaults to the
    circuit's engine-load index; thermal/electrical/deployment inputs remain
    explicit until measured telemetry can supply them.
    """
    if engine_conditions is None:
        engine_conditions = EngineLapConditions(
            mode=tire_conditions.engine_mode,
            engine_load_index=circuit.engine_load_index,
        )
    elif engine_conditions.mode != tire_conditions.engine_mode:
        raise ValueError("Engine mode must be identical in tyre/fuel and engine models")
    # Compute both against the same lap number and shared engine mode.
    race_result = simulate_lap(
        lap=lap, circuit=circuit, weather=weather, compound=compound,
        tyre=tyre_state, fuel_before_kg=fuel_before_kg,
        driver_tire_score=driver_tire_score, conditions=tire_conditions,
        config=race_config,
    )
    engine_result = simulate_engine_lap(
        lap=lap, state=engine_state, conditions=engine_conditions,
        config=engine_config,
    )
    return IntegratedLapResult(lap, race_result, engine_result)
