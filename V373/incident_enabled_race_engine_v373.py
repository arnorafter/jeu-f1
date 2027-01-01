"""V373 — incident-aware additive fork of the validated V91 physical race engine.

The V91 tyre/fuel/temperature and V41 engine models are preserved. This fork
adds deterministic incident effects, persistent damage, real retirements and
disqualifications, Safety Car gap compression, dynamic late-race extension,
and red-flag lap suspension with a standing-grid restart. It does not claim
wet-tyre physics or lateral intra-lap passing telemetry.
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
from V91.f1_integrated_race_engine_v91 import calculate_circuit_affinity_third_gains_v91
from V373.incident_policy_v373 import (
    SAFETY_CAR_MINIMUM_GAP_S_V373,
    STANDING_GRID_RESTART_GAP_S_V373,
    safety_car_compression_adjustment_v373,
    safety_car_order_adjustments_v373,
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
    setup_penalty_seconds_per_lap: float | None = None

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
    require_setup_penalty: bool = False

    def validate(self, cars: Sequence[RaceCarV91]) -> None:
        if self.race_laps < 2 or self.pit_lane_loss_s < 0:
            raise ValueError("Invalid race distance or pit-lane loss")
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
    status: str = "RUNNING"
    retirement_reason: str | None = None


@dataclass(frozen=True)
class RaceResultV91:
    final_standings: Tuple[RaceStandingV91, ...]
    lap_standings: Tuple[RaceStandingV91, ...]
    decisions: Tuple[DriverDecisionLogV91, ...]
    physics_ledger: Tuple[PhysicsLedgerV91, ...]
    pit_events: Tuple[PitEventV91, ...]
    note: str


@dataclass(frozen=True)
class _LapFinishSnapshot:
    elapsed_s: float
    last_lap_s: float
    tyre: TyreState
    engine: EngineState
    fuel_kg: float
    stops: int
    last_mode: str


@dataclass
class _CarState:
    car: RaceCarV91
    tyre: TyreState
    engine: EngineState
    fuel_kg: float
    elapsed_s: float = 0.0
    last_lap_s: float = 0.0
    stops: int = 0
    last_mode: str = "NORMAL"
    lap_completion_times: list[float] = field(default_factory=list)
    finish_snapshots: list[_LapFinishSnapshot] = field(default_factory=list)
    retired: bool = False
    disqualified: bool = False
    retirement_reason: str | None = None
    retirement_lap: int | None = None
    pending_incident_time_loss_s: float = 0.0
    damage_penalty_s_per_lap: float = 0.0
    damage_laps_remaining: int = 0


def _expected_fuel_burn(config: RaceConfigV91, engine_mode: str) -> float:
    from f1_race_physics_v40 import ENGINE_MODES
    return (config.physics_config.fuel_burn_kg_per_km * config.circuit.lap_distance_km
            * config.circuit.engine_load_index * ENGINE_MODES[engine_mode]
            * config.weather.wind_factor)


def simulate_incident_enabled_race_v373(
    cars: Sequence[RaceCarV91],
    config: RaceConfigV91,
    event_source=None,
    event_context_source=None,
    lap_control_source=None,
    incident_effect_source=None,
    progress_snapshot_sink=None,
) -> RaceResultV91:
    """Run an 18-car race with incident effects inside the physical lap loop.

    Base lap times and the V40/V41 physical model remain unchanged. The cars
    sequence is the starting-grid order. event_context_source receives only
    completed prior-lap records and decides the current race-control state;
    incident_effect_source supplies current-lap time loss, damage, repair,
    retirement, disqualification and the reserved __race_control__ state.
    Safety Car laps compress gaps and prohibit on-track overtakes. A late
    restart can extend the distance once; a red flag pauses the current lap
    and resumes that same lap from a standing grid. lap_control_source only
    receives completed prior-lap data and returns player commands.
    """
    if event_source is not None and event_context_source is not None:
        raise ValueError("V101 accepts either event_source or event_context_source, not both")
    if event_source is not None and not callable(event_source):
        raise TypeError("V101 event_source must be callable")
    if event_context_source is not None and not callable(event_context_source):
        raise TypeError("V101 event_context_source must be callable")
    if lap_control_source is not None and not callable(lap_control_source):
        raise TypeError("V101 lap_control_source must be callable")
    if progress_snapshot_sink is not None and not callable(progress_snapshot_sink):
        raise TypeError("V373 progress_snapshot_sink must be callable")
    config.validate(cars)
    by_id = {c.car_id: c for c in cars}
    states = {
        car.car_id: _CarState(
            car, TyreState(car.starting_compound),
            deepcopy(car.initial_engine_state), car.initial_fuel_kg,
            elapsed_s=index * STANDING_GRID_RESTART_GAP_S_V373,
        )
        for index, car in enumerate(cars)
    }
    pit_by_key = {(p.car_id, p.lap): p for p in config.pit_plans}
    decisions: list[DriverDecisionLogV91] = []
    ledger: list[PhysicsLedgerV91] = []
    pit_events: list[PitEventV91] = []
    standings: list[RaceStandingV91] = []
    compounds_used: Dict[str, set[str]] = {c.car_id: {c.starting_compound} for c in cars}
    progress_emitted_until_s = 0.0

    target_laps = config.race_laps
    lap = 1
    previous_safety_car_active = False
    extension_used = False
    while lap <= target_laps:
        # The event source is called once at the start of each lap, using only
        # completed standings from prior laps. It supplies an already-decided
        # race-control state; this engine does not infer incidents or invent rules.
        if event_source is None and event_context_source is None:
            safety_car_active = lap in config.safety_car_laps
        else:
            previous_snapshot = tuple(row for row in standings if row.lap == lap - 1)
            if event_context_source is not None:
                previous_ledger = tuple(row for row in ledger if row.lap == lap - 1)
                previous_pit_events = tuple(row for row in pit_events if row.lap == lap - 1)
                safety_car_active = event_context_source(
                    lap, previous_snapshot, previous_ledger, previous_pit_events
                )
            else:
                safety_car_active = event_source(lap, previous_snapshot)
            if not isinstance(safety_car_active, bool):
                raise ValueError("V101 event source must return a boolean Safety Car state")
        incident_effects: Dict[str, Mapping[str, object]] = {}
        race_control: Mapping[str, object] = {}
        red_flag_active = False
        if incident_effect_source is not None:
            previous_snapshot = tuple(row for row in standings if row.lap == lap - 1)
            previous_ledger = tuple(row for row in ledger if row.lap == lap - 1)
            previous_pit_events = tuple(row for row in pit_events if row.lap == lap - 1)
            supplied_effects = incident_effect_source(
                lap, previous_snapshot, previous_ledger, previous_pit_events
            )
            if not isinstance(supplied_effects, Mapping):
                raise ValueError("V373 incident effect source must return a mapping")
            supplied_effects = dict(supplied_effects)
            race_control = supplied_effects.pop("__race_control__", {})
            if not isinstance(race_control, Mapping):
                raise ValueError("V373 race-control state must be a mapping")
            safety_car_active = bool(race_control.get("safety_car_active", safety_car_active))
            red_flag_active = bool(race_control.get("red_flag_active", False))
            for car_id, effect in supplied_effects.items():
                if car_id not in states or not isinstance(effect, Mapping):
                    raise ValueError("V373 incident effect references an unknown car or invalid effect")
                time_loss = effect.get("time_loss_s", 0.0)
                damage = effect.get("damage_penalty_s_per_lap", 0.0)
                damage_laps = effect.get("damage_laps", 0)
                if any(isinstance(value, bool) or not isinstance(value, (int, float))
                       or not math.isfinite(value) or value < 0
                       for value in (time_loss, damage)):
                    raise ValueError("V373 incident time and damage effects must be finite and non-negative")
                if type(damage_laps) is not int or damage_laps < 0:
                    raise ValueError("V373 damage duration must be a non-negative integer")
                state = states[car_id]
                if effect.get("repair_damage") is True:
                    state.damage_penalty_s_per_lap = 0.0
                    state.damage_laps_remaining = 0
                state.pending_incident_time_loss_s += float(time_loss)
                if float(damage) >= state.damage_penalty_s_per_lap:
                    state.damage_penalty_s_per_lap = float(damage)
                    state.damage_laps_remaining = max(state.damage_laps_remaining, damage_laps)
                if effect.get("retired") is True:
                    state.retired = True
                    state.retirement_reason = str(effect.get("reason") or "Abandon après incident")
                    state.retirement_lap = lap
                    state.elapsed_s += state.pending_incident_time_loss_s
                    state.last_lap_s = state.pending_incident_time_loss_s
                    state.pending_incident_time_loss_s = 0.0
                if effect.get("disqualified") is True:
                    state.disqualified = True
                    state.retirement_reason = str(effect.get("reason") or "Disqualification")
                    state.retirement_lap = lap

        # A red flag suspends the race lap entirely. The same lap is evaluated
        # again after the race-control source publishes the standing-grid restart.
        if red_flag_active:
            previous_safety_car_active = False
            continue

        restart_procedure = str(race_control.get("restart_procedure", ""))
        if restart_procedure == "STANDING_GRID_START":
            grid_cars = sorted(
                (car for car in cars if not states[car.car_id].retired and not states[car.car_id].disqualified),
                key=lambda car: (states[car.car_id].elapsed_s, car.car_id),
            )
            if grid_cars:
                grid_leader_time = min(states[car.car_id].elapsed_s for car in grid_cars)
                for grid_position, car in enumerate(grid_cars):
                    state = states[car.car_id]
                    new_grid_time = grid_leader_time + grid_position * STANDING_GRID_RESTART_GAP_S_V373
                    state.elapsed_s = new_grid_time
                    if state.lap_completion_times:
                        state.lap_completion_times[-1] = new_grid_time
                        if state.finish_snapshots:
                            snapshot = state.finish_snapshots[-1]
                            state.finish_snapshots[-1] = _LapFinishSnapshot(
                                elapsed_s=new_grid_time,
                                last_lap_s=snapshot.last_lap_s,
                                tyre=snapshot.tyre, engine=snapshot.engine,
                                fuel_kg=snapshot.fuel_kg, stops=snapshot.stops,
                                last_mode=snapshot.last_mode,
                            )
        if (
            previous_safety_car_active
            and not safety_car_active
            and restart_procedure == "BEHIND_SAFETY_CAR"
            and not extension_used
            and target_laps - lap < 3
        ):
            target_laps = lap + 3
            extension_used = True

        dynamic_pit_compounds: Dict[str, str] = {}
        dynamic_engine_modes: Dict[str, str] = {}
        if lap_control_source is not None:
            previous_snapshot = tuple(row for row in standings if row.lap == lap - 1)
            previous_ledger = tuple(row for row in ledger if row.lap == lap - 1)
            previous_pit_events = tuple(row for row in pit_events if row.lap == lap - 1)
            directives = lap_control_source(
                lap, previous_snapshot, previous_ledger, previous_pit_events
            )
            if not isinstance(directives, Mapping):
                raise ValueError("V101 lap control source must return a mapping")
            if set(directives) - {"pit_compounds", "engine_modes"}:
                raise ValueError("V101 lap control source returned unsupported directives")
            pit_choices = directives.get("pit_compounds", {})
            engine_choices = directives.get("engine_modes", {})
            if not isinstance(pit_choices, Mapping) or not isinstance(engine_choices, Mapping):
                raise ValueError("V101 lap control choices must be mappings")
            known_ids = set(by_id)
            for car_id, compound in pit_choices.items():
                if car_id not in known_ids or compound not in SLICK_COMPOUNDS:
                    raise ValueError("V101 lap control contains an unknown car or invalid pit compound")
                # A player command may replace the compound of a pre-planned
                # stop on this lap; the stop itself remains on the validated lap.
                dynamic_pit_compounds[car_id] = compound
            for car_id, mode in engine_choices.items():
                if car_id not in known_ids or mode not in ENGINE_MODES:
                    raise ValueError("V101 lap control contains an unknown car or invalid engine mode")
                dynamic_engine_modes[car_id] = mode

        active_before = [car for car in cars if not states[car.car_id].retired and not states[car.car_id].disqualified]
        if not active_before:
            raise RuntimeError("V373 race has no active cars remaining")
        order_before = sorted(active_before, key=lambda c: (states[c.car_id].elapsed_s, c.car_id))
        position_before = {c.car_id: i + 1 for i, c in enumerate(order_before)}
        # Preserve pre-Safety-Car gaps before this lap's physical crossings.
        # The compression model compares these with actual post-lap crossing gaps.
        leader_elapsed_before = states[order_before[0].car_id].elapsed_s
        gap_before_by_id = {
            car.car_id: max(0.0, states[car.car_id].elapsed_s - leader_elapsed_before)
            for car in order_before
        }
        gaps: Dict[str, Tuple[float | None, float | None]] = {}
        for i, car in enumerate(order_before):
            ahead = None if i == 0 else states[car.car_id].elapsed_s - states[order_before[i-1].car_id].elapsed_s
            behind = None if i == len(order_before) - 1 else states[order_before[i+1].car_id].elapsed_s - states[car.car_id].elapsed_s
            gaps[car.car_id] = (ahead, behind)

        for car in cars:
            st = states[car.car_id]
            if st.retired or st.disqualified:
                continue
            engine_mode = dynamic_engine_modes.get(
                car.car_id, config.engine_mode_by_car_lap.get((car.car_id, lap), "Normal")
            )
            expected_burn = _expected_fuel_burn(config, engine_mode)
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
                lap=lap, race_laps=target_laps,
                position=position_before[car.car_id], gap_ahead_s=ahead, gap_behind_s=behind,
                rubber_remaining_percent=rubber_before, tyre_temperature_c=temp_before,
                tyre_cliff_active=cliff_active, engineer_window_remaining_percent=35.0,
                rain_intensity=rain, recommended_compound=st.tyre.compound,
                current_compound=st.tyre.compound, fuel_margin_laps=fuel_margin_laps,
                safety_car=safety_car_active,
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
            safety_car = safety_car_active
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
                race_config=config.physics_config, engine_config=config.engine_config,
            )
            phys = integrated.race_physics
            eng = integrated.engine_physics
            st.fuel_kg = phys.fuel_after_kg
            rng = Random(f"{config.seed}:{car.car_id}:{lap}")
            noise = rng.uniform(-car.pace_variation_s, car.pace_variation_s)
            setup_penalty = 0.0 if getattr(config, "formation_lap", False) else (car.setup_penalty_seconds_per_lap or 0.0)
            affinity_third_gains = calculate_circuit_affinity_third_gains_v91(
                float(getattr(car, "circuit_affinity_delta_s_per_lap", 0.0)),
                formation_lap=getattr(config, "formation_lap", False),
            )
            # The three equal thirds sum to the lap gain; positive gain saves time.
            # Tyre, fuel and engine physics remain a single integrated lap call.
            affinity_lap_gain = sum(affinity_third_gains)
            damage_loss = st.damage_penalty_s_per_lap if st.damage_laps_remaining > 0 else 0.0
            if st.damage_laps_remaining > 0:
                st.damage_laps_remaining -= 1
                if st.damage_laps_remaining == 0:
                    st.damage_penalty_s_per_lap = 0.0
            st.last_lap_s = max(
                1.0,
                car.base_lap_time_s + phys.total_physics_delta_s + noise
                + setup_penalty - affinity_lap_gain
                + st.pending_incident_time_loss_s + damage_loss,
            )
            st.pending_incident_time_loss_s = 0.0
            st.elapsed_s += st.last_lap_s
            st.lap_completion_times.append(st.elapsed_s)
            st.last_mode = decision.driving_mode
            ledger.append(PhysicsLedgerV91(
                lap, car.car_id, car.profile.driver, st.tyre.compound,
                round(fuel_before, 6), round(st.fuel_kg, 6), round(wear_before, 8),
                round(st.tyre.wear, 8), round(st.tyre.temperature_c or 0.0, 4),
                round(phys.total_physics_delta_s, 6), dict(eng.component_health),
                eng.weighted_engine_health, eng.risk_index, safety_car,
                tuple(phys.warnings) + tuple(eng.warnings),
            ))
            # Keep the exact car state at every line crossing, before a planned
            # stop is applied. The final classification may use a crossing
            # after the leader's scheduled finish, so later simulated state
            # must not leak into that car's official result.
            st.finish_snapshots.append(_LapFinishSnapshot(
                elapsed_s=st.elapsed_s,
                last_lap_s=st.last_lap_s,
                tyre=deepcopy(st.tyre),
                engine=deepcopy(st.engine),
                fuel_kg=st.fuel_kg,
                stops=st.stops,
                last_mode=st.last_mode,
            ))

            plan = pit_by_key.get((car.car_id, lap))
            dynamic_compound = dynamic_pit_compounds.get(car.car_id)
            if dynamic_compound is not None:
                # The player's live choice replaces the compound of an existing
                # planned stop, or adds a stop on the selected lap.
                plan = PitPlanV91(lap, car.car_id, dynamic_compound)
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
                st.tyre = TyreState(plan.compound)
                compounds_used[car.car_id].add(plan.compound)
                pit_events.append(PitEventV91(
                    lap, car.car_id, car.profile.driver, car.profile.team,
                    st.stops, old_compound, plan.compound, pit.tyre_change_s,
                    config.pit_lane_loss_s, round(total_loss, 3),
                ))

        if safety_car_active:
            # Preserve on-track order under Safety Car. Pit-lane time may
            # still change positions after the line; on-track passes are blocked.
            sc_order = [
                car for car in order_before
                if not states[car.car_id].retired
                and not states[car.car_id].disqualified
                and states[car.car_id].lap_completion_times
            ]
            sc_crossings = {
                car.car_id: states[car.car_id].lap_completion_times[-1]
                for car in sc_order
            }
            sc_adjustments = safety_car_order_adjustments_v373(
                car_order=tuple(car.car_id for car in sc_order),
                crossing_times_s=sc_crossings,
            )
            for car in sc_order:
                state = states[car.car_id]
                adjustment = sc_adjustments[car.car_id]
                if adjustment <= 0:
                    continue
                state.last_lap_s += adjustment
                state.elapsed_s += adjustment
                state.lap_completion_times[-1] += adjustment
                snapshot = state.finish_snapshots[-1]
                state.finish_snapshots[-1] = _LapFinishSnapshot(
                    elapsed_s=snapshot.elapsed_s + adjustment,
                    last_lap_s=snapshot.last_lap_s + adjustment,
                    tyre=snapshot.tyre, engine=snapshot.engine,
                    fuel_kg=snapshot.fuel_kg, stops=snapshot.stops,
                    last_mode=snapshot.last_mode,
                )

            compression_cars = [
                car for car in cars
                if not states[car.car_id].retired
                and not states[car.car_id].disqualified
                and states[car.car_id].lap_completion_times
            ]
            if compression_cars:
                leader_car = min(
                    compression_cars,
                    key=lambda car: states[car.car_id].lap_completion_times[-1],
                )
                leader_state = states[leader_car.car_id]
                leader_crossing = leader_state.lap_completion_times[-1]
                leader_lap_time = leader_state.last_lap_s
                for car in compression_cars:
                    if car.car_id == leader_car.car_id:
                        continue
                    state = states[car.car_id]
                    crossing_gap = max(
                        0.0, state.lap_completion_times[-1] - leader_crossing
                    )
                    reduction = safety_car_compression_adjustment_v373(
                        gap_before_s=gap_before_by_id.get(car.car_id, crossing_gap),
                        current_crossing_gap_s=crossing_gap,
                        car_lap_time_s=state.last_lap_s,
                        leader_lap_time_s=leader_lap_time,
                    )
                    if reduction <= 0:
                        continue
                    state.last_lap_s = max(leader_lap_time, state.last_lap_s - reduction)
                    state.elapsed_s -= reduction
                    state.lap_completion_times[-1] -= reduction
                    snapshot = state.finish_snapshots[-1]
                    state.finish_snapshots[-1] = _LapFinishSnapshot(
                        elapsed_s=snapshot.elapsed_s - reduction,
                        last_lap_s=max(leader_lap_time, snapshot.last_lap_s - reduction),
                        tyre=snapshot.tyre, engine=snapshot.engine,
                        fuel_kg=snapshot.fuel_kg, stops=snapshot.stops,
                        last_mode=snapshot.last_mode,
                    )

        if progress_snapshot_sink is not None:
            # Emit only the time range for which every active car's progress
            # is known. The watermark advances as each lap's crossings arrive,
            # so snapshots are globally ordered even when cars are lapped.
            active_states = [
                states[car.car_id] for car in cars
                if not states[car.car_id].retired and not states[car.car_id].disqualified
                and states[car.car_id].lap_completion_times
            ]
            if active_states:
                watermark = min(state.lap_completion_times[-1] for state in active_states)
                intervals_by_car = {}
                pit_loss_by_car_lap = {
                    (event.car_id, event.lap): event.total_loss_s for event in pit_events
                }
                for car in cars:
                    state = states[car.car_id]
                    intervals = []
                    previous_crossing = car_index = cars.index(car) * STANDING_GRID_RESTART_GAP_S_V373
                    for lap_index, finish_time in enumerate(state.lap_completion_times, 1):
                        start_time = previous_crossing
                        if lap_index > 1:
                            start_time += pit_loss_by_car_lap.get((car.car_id, lap_index - 1), 0.0)
                        if finish_time > start_time:
                            intervals.append((lap_index, start_time, finish_time))
                        previous_crossing = finish_time
                    intervals_by_car[car.car_id] = intervals
                segment_step_s = 0.5
                tick = progress_emitted_until_s + segment_step_s
                while tick <= watermark + 1e-9:
                    rows = []
                    for car in cars:
                        for lap_index, start_time, finish_time in intervals_by_car[car.car_id]:
                            if start_time <= tick <= finish_time:
                                duration = max(finish_time - start_time, 1e-9)
                                fraction = max(0.0, min(1.0, (tick - start_time) / duration))
                                rows.append({
                                    "car_id": car.car_id, "lap": lap_index,
                                    "distance_m": round(fraction * config.circuit.lap_distance_km * 1000.0, 3),
                                    "speed_kmh": round(config.circuit.lap_distance_km * 1000.0 / duration * 3.6, 3),
                                    "throttle_pct": 100.0, "brake_pct": 0.0,
                                    "lateral_error_m": 0.0, "lateral_offset_m": None,
                                })
                                break
                    if rows:
                        progress_snapshot_sink(round(tick, 3), tuple(rows))
                    tick += segment_step_s
                progress_emitted_until_s = max(progress_emitted_until_s, watermark)

        previous_safety_car_active = safety_car_active
        if lap == target_laps and safety_car_active:
            # Never classify a chequered-flag finish under Safety Car. Once the
            # one-time three-green-lap extension has been used, hold one lap at
            # a time until the incident zone is clear, without granting another
            # three-lap extension.
            target_laps += 1
        # Freeze the classification at the leader's end-of-lap race clock.
        # A car only receives credit for lap crossings whose cumulative time
        # is at or before that clock; slower cars can therefore be genuinely lapped.
        active_after = [car for car in cars if not states[car.car_id].retired and not states[car.car_id].disqualified]
        if not active_after:
            raise RuntimeError("V373 race has no active cars remaining")
        leader_clock = min(states[c.car_id].elapsed_s for c in active_after)
        completed_laps_by_id = {
            c.car_id: (
                len(states[c.car_id].lap_completion_times)
                if states[c.car_id].retired or states[c.car_id].disqualified
                else sum(t <= leader_clock for t in states[c.car_id].lap_completion_times)
            )
            for c in cars
        }
        progress_laps_by_id = {}
        for c in cars:
            crossings = states[c.car_id].lap_completion_times
            completed = completed_laps_by_id[c.car_id]
            if states[c.car_id].retired or states[c.car_id].disqualified:
                progress_laps_by_id[c.car_id] = float(completed)
                continue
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
            key=lambda c: (-progress_laps_by_id[c.car_id], states[c.car_id].elapsed_s, c.car_id),
        )
        leader = leader_clock
        for pos, car in enumerate(order_after, 1):
            st = states[car.car_id]
            rubber = max(0.0, min(100.0, 100.0 * (1.0 - st.tyre.wear)))
            from f1_engine_reliability_v41 import weighted_engine_health
            standings.append(RaceStandingV91(
                lap, completed_laps_by_id[car.car_id], round(progress_laps_by_id[car.car_id], 6), pos, car.car_id, car.profile.driver, car.profile.team,
                round(st.elapsed_s, 3), round(st.elapsed_s - leader, 3),
                round(st.last_lap_s, 3), round(rubber, 3), st.tyre.compound,
                round(st.fuel_kg, 3), st.stops, round(weighted_engine_health(st.engine), 4),
                st.last_mode,
                "DISQUALIFIED" if st.disqualified else "RETIRED" if st.retired else "RUNNING",
                st.retirement_reason,
            ))
        lap += 1

    if config.require_two_slick_compounds:
        missing = [by_id[cid].profile.driver for cid, used in compounds_used.items()
                   if len(used) < 2 and not states[cid].retired and not states[cid].disqualified]
        if missing:
            raise ValueError("Validated race rule not met: each driver must use at least two slick compounds; missing: " + ", ".join(missing))

    # The race is not classified at the leader's finish instant. That instant
    # starts the finish phase: every other car is classified at its first line
    # crossing at or after the leader's scheduled-distance crossing. This is
    # the crossing that actually completes that driver's race, whether it is
    # lap 68, 69, 70, or another lap for a more heavily lapped car.
    active_finishers = [car for car in cars if not states[car.car_id].retired and not states[car.car_id].disqualified]
    if not active_finishers:
        raise RuntimeError("V373 race has no classified finisher")
    leader_finish_time = min(states[c.car_id].lap_completion_times[-1] for c in active_finishers)
    finish_records = []
    for car in active_finishers:
        st = states[car.car_id]
        finish_index = next(
            (index for index, crossing in enumerate(st.lap_completion_times)
             if crossing >= leader_finish_time - 1e-9),
            None,
        )
        if finish_index is None:
            raise RuntimeError(f"No finish-line crossing recorded after leader finish for {car.car_id}")
        finish_records.append((car, finish_index, st.finish_snapshots[finish_index]))

    # Race classification is grouped by completed laps first. Only drivers
    # on the same lap are ordered by their actual finish-line crossing time.
    finish_records.sort(key=lambda item: (-(item[1] + 1), item[2].elapsed_s, item[0].car_id))
    from f1_engine_reliability_v41 import weighted_engine_health
    final_rows = []
    for position, (car, finish_index, snapshot) in enumerate(finish_records, 1):
        rubber = max(0.0, min(100.0, 100.0 * (1.0 - snapshot.tyre.wear)))
        final_rows.append(RaceStandingV91(
            lap=finish_index + 1,
            completed_laps=finish_index + 1,
            progress_laps=float(finish_index + 1),
            position=position,
            car_id=car.car_id,
            driver=car.profile.driver,
            team=car.profile.team,
            elapsed_s=round(snapshot.elapsed_s, 3),
            gap_to_leader_s=round(snapshot.elapsed_s - leader_finish_time, 3),
            last_lap_s=round(snapshot.last_lap_s, 3),
            rubber_remaining_percent=round(rubber, 3),
            compound=snapshot.tyre.compound,
            fuel_remaining_kg=round(snapshot.fuel_kg, 3),
            pit_stops=snapshot.stops,
            engine_health=round(weighted_engine_health(snapshot.engine), 4),
            last_driving_mode=snapshot.last_mode,
            status="FINISHED",
            retirement_reason=None,
        ))
    retired_rows = []
    for car in cars:
        st = states[car.car_id]
        if not (st.retired or st.disqualified):
            continue
        completed = len(st.lap_completion_times)
        retired_rows.append(RaceStandingV91(
            lap=st.retirement_lap or config.race_laps,
            completed_laps=completed,
            progress_laps=float(completed),
            position=0,
            car_id=car.car_id,
            driver=car.profile.driver,
            team=car.profile.team,
            elapsed_s=round(st.elapsed_s, 3),
            gap_to_leader_s=round(max(0.0, st.elapsed_s - leader_finish_time), 3),
            last_lap_s=round(st.last_lap_s, 3),
            rubber_remaining_percent=round(max(0.0, min(100.0, 100.0 * (1.0 - st.tyre.wear))), 3),
            compound=st.tyre.compound,
            fuel_remaining_kg=round(st.fuel_kg, 3),
            pit_stops=st.stops,
            engine_health=round(weighted_engine_health(st.engine), 4),
            last_driving_mode=st.last_mode,
            status="DISQUALIFIED" if st.disqualified else "RETIRED",
            retirement_reason=st.retirement_reason,
        ))
    final_rows.extend(retired_rows)
    final_rows.sort(key=lambda row: (
        2 if row.status == "DISQUALIFIED" else 1 if row.status == "RETIRED" else 0,
        -row.completed_laps, row.elapsed_s, row.car_id,
    ))
    final_rows = [
        RaceStandingV91(
            row.lap, row.completed_laps, row.progress_laps, position, row.car_id,
            row.driver, row.team, row.elapsed_s, row.gap_to_leader_s,
            row.last_lap_s, row.rubber_remaining_percent, row.compound,
            row.fuel_remaining_kg, row.pit_stops, row.engine_health,
            row.last_driving_mode, row.status, row.retirement_reason,
        )
        for position, row in enumerate(final_rows, 1)
    ]
    final = tuple(final_rows)
    # The last lap snapshot exposed to consumers is the official finish order,
    # not the provisional interpolation at the leader's finish instant.
    lap_standings = tuple(row for row in standings if row.lap != target_laps) + final
    return RaceResultV91(
        final, lap_standings, tuple(decisions), tuple(ledger), tuple(pit_events),
        "V373 incident-enabled V91 physical race engine: incident time losses, multi-lap damage, retirements and disqualifications are applied inside the lap loop. "
        "Safety Car laps are physically neutralized; a late restart grants one three-green-lap extension; the finish is held until no Safety Car is active. "
        "Red flags pause the race lap and resume that same lap with a standing-grid restart. "
        "The existing V40/V41 tyre, fuel and engine models remain unchanged.",
    )


__all__ = ["PitPlanV91", "RaceCarV91", "RaceConfigV91", "DriverDecisionLogV91",
           "PhysicsLedgerV91", "PitEventV91", "RaceStandingV91", "RaceResultV91",
           "simulate_incident_enabled_race_v373"]