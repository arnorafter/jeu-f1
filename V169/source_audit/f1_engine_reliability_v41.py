"""V41 exploratory engine-component wear kernel.

Tracks ICE, Turbo, MGU-K and ECU health separately across laps and weekends.
The 40/25/20/15 aggregation weights are inherited from the user's frozen rule.
All wear-rate and stress multipliers are provisional calibration seeds.
This module deliberately outputs a risk index, not an uncalibrated failure
probability, and does not apply replacement penalties automatically.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Iterable, Optional, Tuple

COMPONENTS = ("ICE", "Turbo", "MGU-K", "ECU")
WEIGHTS = {"ICE": 0.40, "Turbo": 0.25, "MGU-K": 0.20, "ECU": 0.15}
MODE_WEAR = {"Economy": 0.82, "Normal": 1.00, "Performance": 1.22}


def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


@dataclass(frozen=True)
class EngineWearConfig:
    # Illustrative loss of health points per lap at normalized stress = 1.
    base_wear_per_lap: Dict[str, float] = field(default_factory=lambda: {
        "ICE": 0.010, "Turbo": 0.012, "MGU-K": 0.009, "ECU": 0.004
    })
    thermal_sensitivity_per_c: float = 0.004
    reference_engine_temp_c: float = 100.0
    max_thermal_factor: float = 1.8
    risk_curve_exponent: float = 2.0

    def validate(self) -> None:
        if set(self.base_wear_per_lap) != set(COMPONENTS):
            raise ValueError("Wear-rate map must contain ICE, Turbo, MGU-K and ECU")
        if any(v < 0 for v in self.base_wear_per_lap.values()):
            raise ValueError("Wear rates cannot be negative")
        if self.thermal_sensitivity_per_c < 0 or self.risk_curve_exponent <= 0:
            raise ValueError("Invalid engine calibration parameter")


@dataclass(frozen=True)
class EngineLapConditions:
    mode: str = "Normal"
    engine_load_index: float = 1.0
    engine_temp_c: float = 100.0
    electrical_temp_c: float = 85.0
    mgu_k_deployment_index: float = 1.0
    gear_shift_intensity: float = 1.0
    cooling_factor: float = 1.0

    def validate(self) -> None:
        if self.mode not in MODE_WEAR:
            raise ValueError("Unknown engine mode")
        for name in ("engine_load_index", "mgu_k_deployment_index", "gear_shift_intensity", "cooling_factor"):
            if not 0.4 <= getattr(self, name) <= 1.8:
                raise ValueError(f"{name} must be between 0.4 and 1.8")


@dataclass
class EngineState:
    health: Dict[str, float] = field(default_factory=lambda: {c: 100.0 for c in COMPONENTS})
    laps_since_install: Dict[str, int] = field(default_factory=lambda: {c: 0 for c in COMPONENTS})
    replacements: Dict[str, int] = field(default_factory=lambda: {c: 0 for c in COMPONENTS})

    def validate(self) -> None:
        if set(self.health) != set(COMPONENTS):
            raise ValueError("Engine state must track all four components")
        if any(not 0 <= v <= 100 for v in self.health.values()):
            raise ValueError("Component health must be between 0 and 100")


@dataclass(frozen=True)
class EngineLapResult:
    lap: int
    mode: str
    component_wear: Dict[str, float]
    component_health: Dict[str, float]
    weighted_engine_health: float
    risk_index: float
    warnings: Tuple[str, ...]


def weighted_engine_health(state: EngineState) -> float:
    state.validate()
    return sum(state.health[c] * WEIGHTS[c] for c in COMPONENTS)


def engine_risk_index(state: EngineState, conditions: EngineLapConditions,
                      config: EngineWearConfig = EngineWearConfig()) -> float:
    """Uncalibrated 0-100 diagnostic index; explicitly NOT a failure probability."""
    state.validate(); conditions.validate(); config.validate()
    weighted_deficit = sum(((100.0 - state.health[c]) / 100.0) ** config.risk_curve_exponent
                           * WEIGHTS[c] for c in COMPONENTS)
    thermal = max(0.0, conditions.engine_temp_c - config.reference_engine_temp_c)
    thermal_factor = 1.0 + min(config.max_thermal_factor - 1.0,
                               thermal * config.thermal_sensitivity_per_c)
    stress_factor = (conditions.engine_load_index * MODE_WEAR[conditions.mode]
                     * conditions.cooling_factor)
    return round(100.0 * weighted_deficit * thermal_factor * stress_factor, 4)


def simulate_engine_lap(*, lap: int, state: EngineState,
                        conditions: EngineLapConditions = EngineLapConditions(),
                        config: EngineWearConfig = EngineWearConfig()) -> EngineLapResult:
    state.validate(); conditions.validate(); config.validate()
    mode_factor = MODE_WEAR[conditions.mode]
    engine_temp_factor = 1.0 + max(0.0, conditions.engine_temp_c - config.reference_engine_temp_c) * config.thermal_sensitivity_per_c
    electrical_temp_factor = 1.0 + max(0.0, conditions.electrical_temp_c - 85.0) * config.thermal_sensitivity_per_c
    engine_temp_factor = _clamp(engine_temp_factor, 0.75, config.max_thermal_factor)
    electrical_temp_factor = _clamp(electrical_temp_factor, 0.75, config.max_thermal_factor)
    cooling_relief = 1.0 / conditions.cooling_factor

    stress = {
        "ICE": conditions.engine_load_index * engine_temp_factor,
        "Turbo": conditions.engine_load_index * engine_temp_factor * 1.10,
        "MGU-K": conditions.mgu_k_deployment_index * electrical_temp_factor,
        "ECU": conditions.gear_shift_intensity * electrical_temp_factor,
    }
    wear = {}
    for comp in COMPONENTS:
        delta = (config.base_wear_per_lap[comp] * stress[comp] * mode_factor * cooling_relief)
        state.health[comp] = _clamp(state.health[comp] - delta, 0.0, 100.0)
        state.laps_since_install[comp] += 1
        wear[comp] = round(delta, 6)
    risk = engine_risk_index(state, conditions, config)
    warnings = []
    for comp in COMPONENTS:
        if state.health[comp] <= 20.0:
            warnings.append(f"{comp}: low-health diagnostic threshold reached (exploratory threshold)")
    return EngineLapResult(lap, conditions.mode, wear,
                           {k: round(v, 6) for k, v in state.health.items()},
                           round(weighted_engine_health(state), 6), risk, tuple(warnings))


def replace_component(state: EngineState, component: str) -> None:
    """Reset one component only; sporting replacement penalties are handled elsewhere."""
    state.validate()
    if component not in COMPONENTS:
        raise ValueError("Unknown engine component")
    state.health[component] = 100.0
    state.laps_since_install[component] = 0
    state.replacements[component] += 1
