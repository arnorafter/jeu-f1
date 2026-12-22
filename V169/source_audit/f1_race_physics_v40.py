"""F1 race-physics kernel V40 (research prototype).

Purpose: connect circuit demand, fuel mass, tire wear, tire temperature,
weather, driver tire management and operating modes in one lap-by-lap ledger.

All newly introduced numeric parameters are EXPLORATORY calibration seeds.
They are not validated gameplay rules and must be fitted to race telemetry.
The V38/V39 prototypes and frozen game rules are left unchanged.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Tuple

COMPOUNDS = ("Soft", "Medium", "Hard")
ENGINE_MODES = {"Economy": 0.95, "Normal": 1.00, "Performance": 1.06}
TYRE_MODES = {"Preservation": 0.82, "Normal": 1.00, "Attack": 1.16}
ENGINE_WEAR_MODES = {"Economy": 0.98, "Normal": 1.00, "Performance": 1.04}


def _clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


@dataclass(frozen=True)
class CircuitProfile:
    name: str
    lap_distance_km: float
    abrasion_index: float = 1.0       # 1.0 = provisional reference surface
    lateral_energy_index: float = 1.0 # fast-corner tyre energy
    traction_index: float = 1.0       # slow-corner traction demand
    braking_index: float = 1.0        # heavy-braking demand
    engine_load_index: float = 1.0    # fuel/engine demand
    reference_track_temp_c: float = 30.0

    def validate(self) -> None:
        if not self.name.strip() or self.lap_distance_km <= 0:
            raise ValueError("Circuit name and positive lap distance are required")
        for key in ("abrasion_index", "lateral_energy_index", "traction_index",
                    "braking_index", "engine_load_index"):
            value = getattr(self, key)
            if not 0.4 <= value <= 1.8:
                raise ValueError(f"{key} must be between 0.4 and 1.8")


@dataclass(frozen=True)
class Weather:
    air_temp_c: float = 22.0
    track_temp_c: Optional[float] = None
    rain_intensity: float = 0.0  # 0 dry, 1 heavy rain; slick-only scope warning applies
    wind_factor: float = 1.0

    def validate(self) -> None:
        if self.track_temp_c is not None and not -10 <= self.track_temp_c <= 70:
            raise ValueError("track_temp_c outside supported range")
        if not 0 <= self.rain_intensity <= 1:
            raise ValueError("rain_intensity must be between 0 and 1")
        if not 0.5 <= self.wind_factor <= 1.5:
            raise ValueError("wind_factor must be between 0.5 and 1.5")


@dataclass(frozen=True)
class CompoundConfig:
    reference_life_km: float
    base_pace_delta_s: float
    cliff_start_wear: float
    cliff_max_penalty_s: float
    cliff_exponent: float
    linear_wear_penalty_s: float
    optimal_temp_low_c: float
    optimal_temp_high_c: float


@dataclass(frozen=True)
class PhysicsConfig:
    # Deliberately separate from validated game rules: all values below are
    # provisional seeds that require calibration from race stints.
    compounds: Dict[str, CompoundConfig] = field(default_factory=lambda: {
        "Soft": CompoundConfig(220.0, 0.00, 0.40, 2.80, 0.25, 0.65, 88.0, 108.0),
        "Medium": CompoundConfig(280.0, 0.25, 0.62, 1.80, 0.85, 0.42, 85.0, 105.0),
        "Hard": CompoundConfig(350.0, 0.50, 0.78, 0.90, 1.00, 0.28, 82.0, 102.0),
    })
    fuel_burn_kg_per_km: float = 0.30
    fuel_mass_wear_per_kg: float = 0.0015
    fuel_mass_time_s_per_kg_lap: float = 0.003
    driver_tire_factor_per_point: float = 0.0015 # existing V38 coefficient retained
    reference_driver_score: int = 74
    track_temp_wear_per_c_above_30: float = 0.012
    overheat_s_per_c: float = 0.035
    underheat_s_per_c: float = 0.025
    slick_wet_grip_penalty_s_at_full_rain: float = 1.20
    safety_car_wear_factor: float = 0.70
    safety_car_fuel_factor: float = 0.65
    traffic_wear_factor_per_unit: float = 0.06
    thermal_relaxation: float = 0.35
    heat_gain_c_per_lap: float = 7.0
    base_temp_offset_c: float = 55.0

    def validate(self) -> None:
        if set(self.compounds) != set(COMPOUNDS):
            raise ValueError("All three slick compounds must be configured")
        for name, cfg in self.compounds.items():
            if cfg.reference_life_km <= 0 or cfg.cliff_max_penalty_s < 0:
                raise ValueError(f"Invalid compound configuration: {name}")
            if not 0 < cfg.cliff_start_wear < 1:
                raise ValueError(f"Invalid cliff threshold for {name}")


@dataclass(frozen=True)
class LapConditions:
    engine_mode: str = "Normal"
    tyre_mode: str = "Normal"
    lift_and_coast_factor: float = 1.0 # 1.0 normal; lower = more lift/coast
    safety_car: bool = False
    traffic_intensity: float = 0.0      # 0 free air, 1 heavy dirty-air/traffic
    setup_wear_factor: float = 1.0      # >1 harsher on tyres; provisional input
    track_temp_c: Optional[float] = None
    rain_intensity: Optional[float] = None
    air_temp_c: Optional[float] = None
    wind_factor: Optional[float] = None

    def validate(self) -> None:
        if self.engine_mode not in ENGINE_MODES:
            raise ValueError("Unknown engine mode")
        if self.tyre_mode not in TYRE_MODES:
            raise ValueError("Unknown tyre mode")
        if not 0.75 <= self.lift_and_coast_factor <= 1.05:
            raise ValueError("lift_and_coast_factor outside supported range")
        if not 0 <= self.traffic_intensity <= 1:
            raise ValueError("traffic_intensity must be between 0 and 1")
        if not 0.75 <= self.setup_wear_factor <= 1.30:
            raise ValueError("setup_wear_factor outside supported range")
        if self.rain_intensity is not None and not 0 <= self.rain_intensity <= 1:
            raise ValueError("lap rain_intensity must be between 0 and 1")
        if self.wind_factor is not None and not 0.5 <= self.wind_factor <= 1.5:
            raise ValueError("lap wind_factor must be between 0.5 and 1.5")


@dataclass
class TyreState:
    compound: str
    wear: float = 0.0              # 0 = new, 1 = nominally exhausted
    temperature_c: Optional[float] = None
    laps_on_set: int = 0


@dataclass(frozen=True)
class LapResult:
    lap: int
    fuel_before_kg: float
    fuel_burn_kg: float
    fuel_after_kg: float
    fuel_mass_time_s: float
    wear_before: float
    wear_increment: float
    wear_after: float
    tyre_temp_before_c: float
    tyre_temp_after_c: float
    compound_base_delta_s: float
    wear_loss_s: float
    thermal_loss_s: float
    wet_slick_loss_s: float
    total_physics_delta_s: float
    tyre_cliff_active: bool
    warnings: Tuple[str, ...]


def tyre_wear_loss(compound: str, wear: float, config: PhysicsConfig) -> Tuple[float, bool]:
    """Nonlinear loss against the same compound's new-tyre reference."""
    c = config.compounds[compound]
    w = _clamp(wear, 0.0, 1.0)
    ordinary = c.linear_wear_penalty_s * w
    if w <= c.cliff_start_wear:
        return ordinary, False
    progress = (w - c.cliff_start_wear) / (1.0 - c.cliff_start_wear)
    cliff = c.cliff_max_penalty_s * (progress ** c.cliff_exponent)
    return ordinary + cliff, True


def _temperature_loss(temp_c: float, c: CompoundConfig, config: PhysicsConfig) -> float:
    hot = max(0.0, temp_c - c.optimal_temp_high_c)
    cold = max(0.0, c.optimal_temp_low_c - temp_c)
    return hot * config.overheat_s_per_c + cold * config.underheat_s_per_c


def simulate_lap(
    *, lap: int, circuit: CircuitProfile, weather: Weather, compound: str,
    tyre: TyreState, fuel_before_kg: float, driver_tire_score: int,
    conditions: LapConditions = LapConditions(), config: PhysicsConfig = PhysicsConfig(),
) -> LapResult:
    circuit.validate(); weather.validate(); conditions.validate(); config.validate()
    if compound not in COMPOUNDS or tyre.compound != compound:
        raise ValueError("Tyre state and selected compound must match")
    if fuel_before_kg < 0:
        raise ValueError("Fuel cannot be negative")
    if not 60 <= driver_tire_score <= 100:
        raise ValueError("Driver tire score must be between 60 and 100")

    c = config.compounds[compound]
    track_temp = (conditions.track_temp_c if conditions.track_temp_c is not None else
                  weather.track_temp_c if weather.track_temp_c is not None else circuit.reference_track_temp_c)
    rain_intensity = conditions.rain_intensity if conditions.rain_intensity is not None else weather.rain_intensity
    wind_factor = conditions.wind_factor if conditions.wind_factor is not None else weather.wind_factor
    temp_before = tyre.temperature_c if tyre.temperature_c is not None else track_temp + 5.0

    # Fuel consumption: distance, engine demand, mode, lift/coast and Safety Car.
    fuel_burn = (config.fuel_burn_kg_per_km * circuit.lap_distance_km
                 * circuit.engine_load_index * ENGINE_MODES[conditions.engine_mode]
                 * conditions.lift_and_coast_factor * wind_factor)
    if conditions.safety_car:
        fuel_burn *= config.safety_car_fuel_factor
    if rain_intensity > 0:
        fuel_burn *= (1.0 - 0.04 * rain_intensity)
    if fuel_burn > fuel_before_kg + 1e-9:
        raise ValueError(f"Insufficient fuel on lap {lap}: need {fuel_burn:.3f} kg, have {fuel_before_kg:.3f} kg")

    # Circuit energy index and normalized distance; fuel mass reduces tire life.
    energy = (0.35 * circuit.lateral_energy_index
              + 0.30 * circuit.traction_index
              + 0.20 * circuit.braking_index
              + 0.15 * circuit.engine_load_index)
    temp_wear = 1.0 + max(0.0, track_temp - 30.0) * config.track_temp_wear_per_c_above_30
    rain_wear = 1.0 - 0.20 * rain_intensity # slick wear only; grip loss added separately
    fuel_load_factor = 1.0 + fuel_before_kg * config.fuel_mass_wear_per_kg
    driver_factor = 1.0 - config.driver_tire_factor_per_point * (driver_tire_score - config.reference_driver_score)
    traffic_factor = 1.0 + conditions.traffic_intensity * config.traffic_wear_factor_per_unit
    sc_factor = config.safety_car_wear_factor if conditions.safety_car else 1.0
    mode_factor = TYRE_MODES[conditions.tyre_mode] * ENGINE_WEAR_MODES[conditions.engine_mode]
    wear_increment = ((circuit.lap_distance_km / c.reference_life_km)
                      * circuit.abrasion_index * energy * temp_wear * rain_wear
                      * fuel_load_factor * driver_factor * traffic_factor
                      * conditions.setup_wear_factor * sc_factor * mode_factor)
    wear_before = tyre.wear
    wear_after = wear_before + wear_increment

    # Tire temperature is a separate state from physical wear. It can recover.
    air_temp = conditions.air_temp_c if conditions.air_temp_c is not None else weather.air_temp_c
    heat_target = (track_temp + config.base_temp_offset_c - 0.08 * (track_temp - air_temp)
                   + config.heat_gain_c_per_lap * energy * mode_factor
                   + 4.0 * conditions.traffic_intensity
                   - 8.0 * rain_intensity)
    if conditions.safety_car:
        heat_target -= 10.0
    temp_after = temp_before + config.thermal_relaxation * (heat_target - temp_before)
    thermal_loss = _temperature_loss(temp_after, c, config)
    wear_loss, cliff_active = tyre_wear_loss(compound, wear_after, config)
    wet_loss = config.slick_wet_grip_penalty_s_at_full_rain * rain_intensity
    fuel_mass_loss = fuel_before_kg * config.fuel_mass_time_s_per_kg_lap
    total = c.base_pace_delta_s + wear_loss + thermal_loss + wet_loss + fuel_mass_loss
    warnings: List[str] = []
    if rain_intensity >= 0.25:
        warnings.append("Slick-only model: intermediate/wet tyre selection is not represented yet")
    if wear_after >= 1.0:
        warnings.append("Nominal tire life exceeded; severe degradation/retirement logic remains to be calibrated")
    if cliff_active:
        warnings.append("Tire cliff zone reached")

    tyre.wear = wear_after
    tyre.temperature_c = temp_after
    tyre.laps_on_set += 1
    return LapResult(
        lap, round(fuel_before_kg, 6), round(fuel_burn, 6), round(fuel_before_kg-fuel_burn, 6),
        round(fuel_mass_loss, 6), round(wear_before, 6), round(wear_increment, 6),
        round(wear_after, 6), round(temp_before, 3), round(temp_after, 3),
        c.base_pace_delta_s, round(wear_loss, 6), round(thermal_loss, 6),
        round(wet_loss, 6), round(total, 6), cliff_active, tuple(warnings))


def simulate_stint(*, circuit: CircuitProfile, weather: Weather, compound: str,
                   laps: int, starting_fuel_kg: float, driver_tire_score: int,
                   conditions_by_lap: Optional[Iterable[LapConditions]] = None,
                   config: PhysicsConfig = PhysicsConfig()) -> Tuple[LapResult, ...]:
    if laps < 1:
        raise ValueError("Stint must contain at least one lap")
    conditions = list(conditions_by_lap) if conditions_by_lap is not None else [LapConditions()] * laps
    if len(conditions) != laps:
        raise ValueError("One conditions record is required for every lap")
    tyre = TyreState(compound)
    fuel = starting_fuel_kg
    results: List[LapResult] = []
    for i, cond in enumerate(conditions, 1):
        result = simulate_lap(lap=i, circuit=circuit, weather=weather, compound=compound,
                              tyre=tyre, fuel_before_kg=fuel, driver_tire_score=driver_tire_score,
                              conditions=cond, config=config)
        results.append(result)
        fuel = result.fuel_after_kg
    return tuple(results)


def circuit_profile_template() -> Tuple[dict, ...]:
    """Empty profile rows: deliberately no fabricated circuit characteristics."""
    names = ["Abu Dhabi", "Mexico", "Canada", "Brazil", "Australia", "Great Britain",
             "Monza", "Imola", "Spain", "Austria", "Hockenheim", "Nürburgring",
             "Netherlands", "Japan", "Spa-Francorchamps", "Bahrain", "USA Austin", "China"]
    return tuple({"circuit": n, "lap_distance_km": None, "abrasion_index": None,
                  "lateral_energy_index": None, "traction_index": None,
                  "braking_index": None, "engine_load_index": None,
                  "reference_track_temp_c": None, "data_status": "TO CALIBRATE"} for n in names)
