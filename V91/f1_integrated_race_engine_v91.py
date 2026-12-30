"""V91 — per-car V40/V41 physical race integration for the approved 18-driver grid.

This layer is deliberately an adapter: it does not change frozen sporting rules,
coefficients, roster data, or any V39–V60 module. It advances tyre/fuel physics
and ICE/Turbo/MGU-K/ECU health for every car on the same lap, while consuming
externally supplied pit plans and Safety Car laps. It does not invent wet-tyre
physics, passing windows, SC field compression, or failure probabilities.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
import math
from random import Random
from typing import Dict, Mapping, Sequence, Tuple

from f1_driver_ai_v51 import (
    DriverProfileV51, RaceSituationV51, DriverDecisionV51,
    decide_driver_action_v51, validate_roster_v51,
)
from f1_race_field_v50 import PitStopModelV50, calculate_tyre_change_v50
from f1_race_physics_v40 import (
    CircuitProfile, Weather, LapConditions, PhysicsConfig, TyreState,
)
from f1_engine_reliability_v41 import (
    EngineState, EngineLapConditions, EngineWearConfig,
)
from f1_integrated_physics_v41 import simulate_integrated_lap
from V282.tactical_profile_source_audit_v282 import physics_config_for_tactics_v282
from f1_physics_state_snapshot_v215 import (
    RacePhysicsSnapshotV215, clone_snapshot_v215, create_snapshot_v215,
    validate_snapshot_v215,
)

SLICK_COMPOUNDS = ("Soft", "Medium", "Hard")
ENGINE_MODES = ("Economy", "Normal", "Performance")


@dataclass(frozen=True)
class PitPlanV91:
    lap: int
    car_id: str
    compound: str

    def validate(self, race_laps: int) -> None:
        if not 1 <= self.lap < race_laps:
            raise ValueError("Pit plan lap must be before the final lap")
        if not self.car_id or self.compound not in SLICK_COMPOUNDS:
            raise ValueError("Pit plan requires a car ID and a dry slick compound")


@dataclass(frozen=True)
class RaceCarV91:
    car_id: str
    profile: DriverProfileV51
    base_lap_time_s: float
    initial_fuel_kg: float
    starting_compound: str
    crew_skill: int = 70
    pace_variation_s: float = 0.0
    initial_engine_state: EngineState = field(default_factory=EngineState, compare=False)
    initial_state: RacePhysicsSnapshotV215 | None = field(default=None, compare=False)
    setup_penalty_seconds_per_lap: float | None = None
    circuit_affinity_delta_s_per_meter: float = 0.0
    circuit_affinity_lap_length_m: float | None = None

    def validate(self, race_laps: int) -> None:
        self.profile.validate()
        if not self.car_id.strip() or self.base_lap_time_s <= 0 or self.initial_fuel_kg <= 0:
            raise ValueError("Car ID, positive base lap time and positive starting fuel are required")
        if self.starting_compound not in SLICK_COMPOUNDS:
            raise ValueError("V91 currently supports dry slick compounds only")
        if not 0 <= self.crew_skill <= 100 or self.pace_variation_s < 0:
            raise ValueError("Invalid crew skill or pace variation")
        penalty = self.setup_penalty_seconds_per_lap
        if penalty is not None and (isinstance(penalty, bool) or not isinstance(penalty, (int, float)) or not math.isfinite(penalty) or penalty < 0):
            raise ValueError("Setup penalty must be a finite non-negative number of seconds per lap")
        self.initial_engine_state.validate()
        affinity_rate = self.circuit_affinity_delta_s_per_meter
        if isinstance(affinity_rate, bool) or not isinstance(affinity_rate, (int, float)) or not math.isfinite(affinity_rate):
            raise ValueError("Circuit affinity rate must be finite seconds per meter")
        affinity_length = self.circuit_affinity_lap_length_m
        if affinity_length is not None and (isinstance(affinity_length, bool) or not isinstance(affinity_length, (int, float)) or not math.isfinite(affinity_length) or affinity_length <= 0):
            raise ValueError("Circuit affinity lap length must be positive and finite")
        if affinity_rate != 0 and affinity_length is None:
            raise ValueError("A non-zero circuit affinity rate requires its validated lap length")
        if self.initial_state is not None:
            validate_snapshot_v215(self.initial_state, self.car_id)
            if self.initial_state.tyre_state.compound != self.starting_compound:
                raise ValueError("V91 starting compound must match the restored V215 tyre state")


@dataclass(frozen=True)
class RaceConfigV91:
    race_laps: int
    circuit: CircuitProfile
    weather: Weather = Weather()
    pit_lane_loss_s: float = 0.0
    safety_car_laps: Tuple[int, ...] = ()
    rain_by_lap: Mapping[int, float] = field(default_factory=dict)
    engine_mode_by_car_lap: Mapping[Tuple[str, int], str] = field(default_factory=dict)
    traffic_intensity_by_car_lap: Mapping[Tuple[str, int], float] = field(default_factory=dict)
    pit_plans: Tuple[PitPlanV91, ...] = ()
    seed: int = 20261219
    pit_model: PitStopModelV50 = field(default_factory=PitStopModelV50)
    physics_config: PhysicsConfig = field(default_factory=PhysicsConfig)
    engine_config: EngineWearConfig = field(default_factory=EngineWearConfig)
    require_two_slick_compounds: bool = True
    start_lap: int = 1
    end_lap: int | None = None
    formation_lap: bool = False
    starting_order: Tuple[str, ...] = ()
    require_setup_penalty: bool = False

    def validate(self, cars: Sequence[RaceCarV91]) -> None:
        if self.race_laps < (2 if self.require_two_slick_compounds else 1) or self.pit_lane_loss_s < 0:
            raise ValueError("Invalid race distance or pit-lane loss")
        final_lap = self.race_laps if self.end_lap is None else self.end_lap
        if (not isinstance(self.start_lap, int) or isinstance(self.start_lap, bool)
                or not isinstance(final_lap, int) or isinstance(final_lap, bool)
                or not 1 <= self.start_lap <= final_lap <= self.race_laps):
            raise ValueError("V91 segment lap range must be within the complete race distance")
        if self.formation_lap:
            if self.start_lap != 1 or final_lap != 1 or self.require_two_slick_compounds:
                raise ValueError("V91 formation phase must be exactly one non-classified physical lap")
            if (self.pit_plans or self.safety_car_laps or self.rain_by_lap
                    or self.engine_mode_by_car_lap or self.traffic_intensity_by_car_lap):
                raise ValueError("V91 formation phase cannot contain race pit, Safety Car, weather or per-lap race schedules")
        self.circuit.validate(); self.weather.validate()
        if self.weather.rain_intensity > 0:
            raise ValueError("V91 dry integration is fail-closed: intermediate/wet tyre physics is not integrated")
        self.pit_model.validate(); self.physics_config.validate(); self.engine_config.validate()
        if len(cars) != 18:
            raise ValueError("The integrated race engine requires exactly 18 cars")
        if len({c.car_id for c in cars}) != 18:
            raise ValueError("Car IDs must be unique")
        validate_roster_v51([c.profile for c in cars])
        for car in cars:
            car.validate(self.race_laps)
        if self.require_setup_penalty and any(car.setup_penalty_seconds_per_lap is None for car in cars):
            raise ValueError("Approved setup penalty is required for every car; race start blocked")
        if any(not 1 <= lap <= self.race_laps for lap in self.safety_car_laps):
            raise ValueError("Safety Car lap outside race distance")
        if len(set(self.safety_car_laps)) != len(self.safety_car_laps):
            raise ValueError("Safety Car laps must be unique")
        for lap, rain in self.rain_by_lap.items():
            if not 1 <= lap <= self.race_laps or not 0 <= rain <= 1:
                raise ValueError("Invalid rain schedule")
            if rain > 0:
                raise ValueError("V91 dry integration is fail-closed: intermediate/wet tyre physics is not integrated")
        known_ids = {c.car_id for c in cars}
        if self.starting_order and (len(self.starting_order) != 18
                or len(set(self.starting_order)) != 18 or set(self.starting_order) != known_ids):
            raise ValueError("V91 starting_order must contain each of the 18 car IDs exactly once")
        for key, mode in self.engine_mode_by_car_lap.items():
            if len(key) != 2 or key[0] not in known_ids or not 1 <= key[1] <= self.race_laps or mode not in ENGINE_MODES:
                raise ValueError("Invalid per-car engine mode schedule")
        for key, intensity in self.traffic_intensity_by_car_lap.items():
            if len(key) != 2 or key[0] not in known_ids or not 1 <= key[1] <= self.race_laps or not 0 <= intensity <= 1:
                raise ValueError("Traffic intensity must be supplied per car/lap in range 0..1")
        plan_keys = set()
        for plan in self.pit_plans:
            plan.validate(self.race_laps)
            if plan.car_id not in {c.car_id for c in cars}:
                raise ValueError("Pit plan references an unknown car")
            key = (plan.car_id, plan.lap)
            if key in plan_keys:
                raise ValueError("A car cannot have two pit plans on the same lap")
            plan_keys.add(key)


@dataclass(frozen=True)
class DriverDecisionLogV91:
    lap: int
    car_id: str
    driver: str
    position_before_lap: int
    driving_mode: str
    pit_recommendation: str
    rubber_before_percent: float
    tyre_temperature_c: float
    explanation: Tuple[str, ...]


@dataclass(frozen=True)
class PhysicsLedgerV91:
    lap: int
    car_id: str
    driver: str
    compound: str
    fuel_before_kg: float
    fuel_after_kg: float
    tyre_wear_before: float
    tyre_wear_after: float
    tyre_temperature_after_c: float
    tyre_physics_delta_s: float
    engine_health: Mapping[str, float]
    weighted_engine_health: float
    engine_risk_index: float
    safety_car: bool
    warnings: Tuple[str, ...]


@dataclass(frozen=True)
class PitEventV91:
    lap: int
    car_id: str
    driver: str
    team: str
    stop_number: int
    compound_before: str
    compound_fitted: str
    tyre_change_s: float
    pit_lane_loss_s: float
    total_loss_s: float


@dataclass(frozen=True)
class RaceStandingV91:
    lap: int
    completed_laps: int
    progress_laps: float
    position: int
    car_id: str
    driver: str
    team: str
    elapsed_s: float
    gap_to_leader_s: float
    last_lap_s: float
    rubber_remaining_percent: float
    compound: str
    fuel_remaining_kg: float
    pit_stops: int
    engine_health: float
    last_driving_mode: str


@dataclass(frozen=True)
class RaceResultV91:
    final_standings: Tuple[RaceStandingV91, ...]
    lap_standings: Tuple[RaceStandingV91, ...]
    decisions: Tuple[DriverDecisionLogV91, ...]
    physics_ledger: Tuple[PhysicsLedgerV91, ...]
    pit_events: Tuple[PitEventV91, ...]
    note: str
    final_states: Tuple[RacePhysicsSnapshotV215, ...] = ()


@dataclass
class _CarState:
    car: RaceCarV91
    tyre: TyreState
    engine: EngineState
    fuel_kg: float
    elapsed_s: float = 0.0
    race_elapsed_s: float = 0.0
    last_lap_s: float = 0.0
    stops: int = 0
    last_mode: str = "NORMAL"
    lap_completion_times: list[float] = field(default_factory=list)


def _initial_car_state_v91(car: RaceCarV91) -> _CarState:
    if car.initial_state is None:
        return _CarState(car, TyreState(car.starting_compound),
                         deepcopy(car.initial_engine_state), car.initial_fuel_kg)
    snapshot = clone_snapshot_v215(car.initial_state)
    return _CarState(
        car, snapshot.tyre_state, snapshot.engine_state, snapshot.fuel_kg,
        elapsed_s=snapshot.elapsed_s, race_elapsed_s=snapshot.race_elapsed_s,
        last_lap_s=snapshot.last_lap_s,
        stops=snapshot.stops, last_mode=snapshot.last_mode,
        lap_completion_times=list(snapshot.lap_completion_times),
    )


def calculate_circuit_affinity_delta_for_lap_v91(rate_s_per_meter: float, lap_distance_m: float, *, formation_lap: bool = False) -> float:
    """Accumulate a signed seconds-per-meter rate over one complete lap."""
    if isinstance(rate_s_per_meter, bool) or not isinstance(rate_s_per_meter, (int, float)) or not math.isfinite(rate_s_per_meter):
        raise ValueError("Affinity rate must be finite seconds per meter")
    if isinstance(lap_distance_m, bool) or not isinstance(lap_distance_m, (int, float)) or not math.isfinite(lap_distance_m) or lap_distance_m <= 0:
        raise ValueError("Lap distance must be a positive finite number of meters")
    return 0.0 if formation_lap else float(rate_s_per_meter) * float(lap_distance_m)


def calculate_circuit_affinity_sector_deltas_v91(
    rate_s_per_meter: float, lap_distance_m: float, *, formation_lap: bool = False,
) -> Tuple[float, float, float]:
    """Return three equal signed affinity time contributions for equal-distance sectors."""
    total = calculate_circuit_affinity_delta_for_lap_v91(
        rate_s_per_meter, lap_distance_m, formation_lap=formation_lap,
    )
    sector = total / 3.0
    return (sector, sector, sector)


def _expected_fuel_burn(
    config: RaceConfigV91, engine_mode: str, physics_config: PhysicsConfig | None = None,
) -> float:
    from f1_race_physics_v40 import ENGINE_MODES
    physics = config.physics_config if physics_config is None else physics_config
    return (physics.fuel_burn_kg_per_km * config.circuit.lap_distance_km
            * config.circuit.engine_load_index * ENGINE_MODES[engine_mode]
            * config.weather.wind_factor)


def simulate_integrated_race_v91(cars: Sequence[RaceCarV91], config: RaceConfigV91) -> RaceResultV91:
    """Run 18 driver profiles through V40/V41 physical state each lap.

    Base lap times are caller-supplied reference laps. V40 physics deltas are
    added once per lap. Driver AI selects tyre-management mode; engine modes,
    traffic inputs, pit stops and Safety Car laps are explicit inputs. The
    Safety Car flag affects the V40 physical model, but peloton compression,
    restart ordering and passing geometry remain outside this release.
    """
    config.validate(cars)
    by_id = {c.car_id: c for c in cars}
    states = {c.car_id: _initial_car_state_v91(c) for c in cars}
    physics_by_car = {
        c.car_id: physics_config_for_tactics_v282(config.physics_config, c.profile.tactics)
        for c in cars
    }
    pit_by_key = {(p.car_id, p.lap): p for p in config.pit_plans}
    order_rank = {car_id: index for index, car_id in enumerate(config.starting_order)}
    def grid_tie_key(car_id: str):
        return order_rank.get(car_id, car_id)
    decisions: list[DriverDecisionLogV91] = []
    ledger: list[PhysicsLedgerV91] = []
    pit_events: list[PitEventV91] = []
    standings: list[RaceStandingV91] = []
    compounds_used: Dict[str, set[str]] = {
        c.car_id: (set(c.initial_state.compounds_used) if c.initial_state is not None
                   else {c.starting_compound})
        for c in cars
    }
    final_lap = config.race_laps if config.end_lap is None else config.end_lap

    for lap in range(config.start_lap, final_lap + 1):
        order_before = sorted(cars, key=lambda c: (states[c.car_id].race_elapsed_s, grid_tie_key(c.car_id)))
        position_before = {c.car_id: i + 1 for i, c in enumerate(order_before)}
        gaps: Dict[str, Tuple[float | None, float | None]] = {}
        for i, car in enumerate(order_before):
            ahead = None if i == 0 else states[car.car_id].race_elapsed_s - states[order_before[i-1].car_id].race_elapsed_s
            behind = None if i == 17 else states[order_before[i+1].car_id].race_elapsed_s - states[car.car_id].race_elapsed_s
            gaps[car.car_id] = (ahead, behind)

        for car in cars:
            st = states[car.car_id]
            engine_mode = config.engine_mode_by_car_lap.get((car.car_id, lap), "Normal")
            expected_burn = _expected_fuel_burn(config, engine_mode, physics_by_car[car.car_id])
            fuel_margin_laps = st.fuel_kg / max(expected_burn, 1e-9)
            rain = float(config.rain_by_lap.get(lap, 0.0))
            ahead, behind = gaps[car.car_id]
            rubber_before = max(0.0, min(100.0, 100.0 * (1.0 - st.tyre.wear)))
            temp_before = st.tyre.temperature_c
            if temp_before is None:
                temp_before = (config.weather.track_temp_c if config.weather.track_temp_c is not None
                               else config.circuit.reference_track_temp_c) + 5.0
            cliff_active = st.tyre.wear >= config.physics_config.compounds[st.tyre.compound].cliff_start_wear
            situation = RaceSituationV51(
                lap=lap, race_laps=config.race_laps,
                position=position_before[car.car_id], gap_ahead_s=ahead, gap_behind_s=behind,
                rubber_remaining_percent=rubber_before, tyre_temperature_c=temp_before,
                tyre_cliff_active=cliff_active, engineer_window_remaining_percent=35.0,
                rain_intensity=rain, recommended_compound=st.tyre.compound,
                current_compound=st.tyre.compound, fuel_margin_laps=fuel_margin_laps,
                safety_car=lap in config.safety_car_laps,
            )
            decision: DriverDecisionV51 = decide_driver_action_v51(car.profile, situation)
            decisions.append(DriverDecisionLogV91(
                lap, car.car_id, car.profile.driver, position_before[car.car_id],
                decision.driving_mode, decision.pit_recommendation,
                round(rubber_before, 3), round(temp_before, 2), decision.explanation,
            ))
            tyre_mode = {"ATTACK": "Attack", "PRESERVE": "Preservation",
                         "DEFEND": "Normal", "NORMAL": "Normal"}[decision.driving_mode]
            traffic = config.traffic_intensity_by_car_lap.get((car.car_id, lap), 0.0)
            safety_car = lap in config.safety_car_laps
            tyre_conditions = LapConditions(
                engine_mode=engine_mode, tyre_mode=tyre_mode,
                safety_car=safety_car, traffic_intensity=traffic,
                rain_intensity=rain,
            )
            engine_conditions = EngineLapConditions(
                mode=engine_mode, engine_load_index=config.circuit.engine_load_index,
            )
            fuel_before = st.fuel_kg
            wear_before = st.tyre.wear
            integrated = simulate_integrated_lap(
                lap=lap, circuit=config.circuit, weather=config.weather,
                compound=st.tyre.compound, tyre_state=st.tyre, engine_state=st.engine,
                fuel_before_kg=fuel_before, driver_tire_score=car.profile.tyre_management,
                tire_conditions=tyre_conditions, engine_conditions=engine_conditions,
                race_config=physics_by_car[car.car_id], engine_config=config.engine_config,
            )
            phys = integrated.race_physics
            eng = integrated.engine_physics
            st.fuel_kg = phys.fuel_after_kg
            rng = Random(f"{config.seed}:{car.car_id}:{lap}")
            noise = rng.uniform(-car.pace_variation_s, car.pace_variation_s)
            setup_penalty = 0.0 if config.formation_lap else (car.setup_penalty_seconds_per_lap or 0.0)
            st.last_lap_s = max(1.0, car.base_lap_time_s + phys.total_physics_delta_s + noise + setup_penalty)
            st.elapsed_s += st.last_lap_s
            if not config.formation_lap:
                st.race_elapsed_s += st.last_lap_s
                st.lap_completion_times.append(st.race_elapsed_s)
            st.last_mode = decision.driving_mode
            ledger.append(PhysicsLedgerV91(
                lap, car.car_id, car.profile.driver, st.tyre.compound,
                round(fuel_before, 6), round(st.fuel_kg, 6), round(wear_before, 8),
                round(st.tyre.wear, 8), round(st.tyre.temperature_c or 0.0, 4),
                round(phys.total_physics_delta_s, 6), dict(eng.component_health),
                eng.weighted_engine_health, eng.risk_index, safety_car,
                tuple(phys.warnings) + tuple(eng.warnings),
            ))

            plan = pit_by_key.get((car.car_id, lap))
            if plan is not None:
                old_compound = st.tyre.compound
                st.stops += 1
                pit = calculate_tyre_change_v50(
                    team=car.profile.team, crew_skill=car.crew_skill,
                    stop_number=st.stops, car_id=car.car_id,
                    seed=config.seed, config=config.pit_model,
                )
                total_loss = config.pit_lane_loss_s + pit.tyre_change_s
                st.elapsed_s += total_loss
                st.race_elapsed_s += total_loss
                st.tyre = TyreState(plan.compound)
                compounds_used[car.car_id].add(plan.compound)
                pit_events.append(PitEventV91(
                    lap, car.car_id, car.profile.driver, car.profile.team,
                    st.stops, old_compound, plan.compound, pit.tyre_change_s,
                    config.pit_lane_loss_s, round(total_loss, 3),
                ))

        # Freeze the classification at the leader's end-of-lap race clock.
        # A car only receives credit for lap crossings whose cumulative time
        # is at or before that clock; slower cars can therefore be genuinely lapped.
        leader_clock = min(states[c.car_id].race_elapsed_s for c in cars)
        completed_laps_by_id = {
            c.car_id: sum(t <= leader_clock for t in states[c.car_id].lap_completion_times)
            for c in cars
        }
        progress_laps_by_id = {}
        for c in cars:
            crossings = states[c.car_id].lap_completion_times
            completed = completed_laps_by_id[c.car_id]
            previous_crossing = crossings[completed - 1] if completed else 0.0
            if completed < len(crossings):
                next_crossing = crossings[completed]
                fraction = (leader_clock - previous_crossing) / max(next_crossing - previous_crossing, 1e-9)
                fraction = max(0.0, min(1.0, fraction))
            else:
                fraction = 0.0
            progress_laps_by_id[c.car_id] = completed + fraction
        order_after = sorted(
            cars,
            key=lambda c: (-progress_laps_by_id[c.car_id], states[c.car_id].race_elapsed_s, grid_tie_key(c.car_id)),
        )
        leader = states[order_after[0].car_id].race_elapsed_s
        for pos, car in enumerate(order_after, 1):
            st = states[car.car_id]
            rubber = max(0.0, min(100.0, 100.0 * (1.0 - st.tyre.wear)))
            from f1_engine_reliability_v41 import weighted_engine_health
            standings.append(RaceStandingV91(
                lap, completed_laps_by_id[car.car_id], round(progress_laps_by_id[car.car_id], 6), pos, car.car_id, car.profile.driver, car.profile.team,
                round(st.race_elapsed_s, 3), round(st.race_elapsed_s - leader, 3),
                round(st.last_lap_s, 3), round(rubber, 3), st.tyre.compound,
                round(st.fuel_kg, 3), st.stops, round(weighted_engine_health(st.engine), 4),
                st.last_mode,
            ))

    if config.require_two_slick_compounds:
        missing = [by_id[cid].profile.driver for cid, used in compounds_used.items() if len(used) < 2]
        if missing:
            raise ValueError("Validated race rule not met: each driver must use at least two slick compounds; missing: " + ", ".join(missing))
    final = tuple(row for row in standings if row.lap == final_lap)
    final_states = tuple(
        create_snapshot_v215(
            car_id=car.car_id, tyre_state=states[car.car_id].tyre,
            engine_state=states[car.car_id].engine, fuel_kg=states[car.car_id].fuel_kg,
            elapsed_s=states[car.car_id].elapsed_s, last_lap_s=states[car.car_id].last_lap_s,
            stops=states[car.car_id].stops, last_mode=states[car.car_id].last_mode,
            lap_completion_times=states[car.car_id].lap_completion_times,
            compounds_used=compounds_used[car.car_id],
            race_elapsed_s=states[car.car_id].race_elapsed_s,
        )
        for car in cars
    )
    return RaceResultV91(
        final, tuple(standings), tuple(decisions), tuple(ledger), tuple(pit_events),
        "V91 integrated physical race prototype: 18 driver profiles; V40 tyre/fuel/temperature and V41 engine health advance per car on the same lap. "
        "No failure probability, wet/intermediate physics, geometric passing, or full Safety Car field compression is claimed. "
        "All V40/V41 calibration seeds remain exploratory; frozen sporting rules and coefficients are unchanged.",
        final_states,
    )


__all__ = ["PitPlanV91", "RaceCarV91", "RaceConfigV91", "DriverDecisionLogV91",
           "PhysicsLedgerV91", "PitEventV91", "RaceStandingV91", "RaceResultV91",
           "simulate_integrated_race_v91"]