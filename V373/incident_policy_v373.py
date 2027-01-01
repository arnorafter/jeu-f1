"""V373 — deterministic race-incident, penalty and race-control policy.

Rates below are gameplay calibration parameters, not claims about real-world
F1 accident frequencies. They are fixed, seeded, bounded and regression-tested.
Only the explicitly modeled live race state is consumed; no future information.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from math import isfinite
from random import Random
from typing import Mapping, Sequence


class IncidentKindV373(str, Enum):
    DRIVER_ERROR = "DRIVER_ERROR"
    OFF_TRACK = "OFF_TRACK"
    SPIN = "SPIN"
    COLLISION = "COLLISION"
    MECHANICAL_FAILURE = "MECHANICAL_FAILURE"


class IncidentSeverityV373(str, Enum):
    LIGHT = "LIGHT"
    MODERATE = "MODERATE"
    SERIOUS = "SERIOUS"
    SEVERE = "SEVERE"
    VERY_SEVERE = "VERY_SEVERE"


class PenaltyKindV373(str, Enum):
    WARNING = "WARNING"
    TIME_5_SECONDS = "TIME_5_SECONDS"
    TIME_10_SECONDS = "TIME_10_SECONDS"
    DRIVE_THROUGH = "DRIVE_THROUGH"
    STOP_GO_10_SECONDS = "STOP_GO_10_SECONDS"
    DISQUALIFICATION = "DISQUALIFICATION"


class RaceFlagV373(str, Enum):
    GREEN = "GREEN"
    LOCAL_YELLOW = "LOCAL_YELLOW"
    DOUBLE_YELLOW = "DOUBLE_YELLOW"
    SAFETY_CAR = "SAFETY_CAR"
    RED = "RED"


class RestartProcedureV373(str, Enum):
    NORMAL_GREEN = "NORMAL_GREEN"
    BEHIND_SAFETY_CAR = "BEHIND_SAFETY_CAR"
    STANDING_GRID_START = "STANDING_GRID_START"


@dataclass(frozen=True)
class IncidentThresholdsV373:
    # Per-car, per-lap baseline probabilities. Spectacular events are rare.
    driver_error_rate: float = 0.00180
    off_track_rate: float = 0.00065
    spin_rate: float = 0.00010
    mechanical_failure_rate: float = 0.000035
    close_battle_collision_rate: float = 0.00010

    close_battle_gap_s: float = 0.65
    worn_tyre_threshold: float = 0.75
    critical_tyre_threshold: float = 0.88
    high_engine_risk_threshold: float = 0.60
    critical_engine_risk_threshold: float = 0.80
    rain_risk_threshold: float = 0.40
    traffic_risk_threshold: float = 0.60

    driver_error_time_loss_min_s: float = 1.5
    driver_error_time_loss_max_s: float = 3.5
    off_track_time_loss_min_s: float = 3.0
    off_track_time_loss_max_s: float = 7.0
    spin_time_loss_min_s: float = 8.0
    spin_time_loss_max_s: float = 15.0
    collision_time_loss_min_s: float = 10.0
    collision_time_loss_max_s: float = 25.0
    mechanical_time_loss_min_s: float = 12.0
    mechanical_time_loss_max_s: float = 30.0

    spin_retirement_probability: float = 0.02
    collision_retirement_probability: float = 0.12
    mechanical_retirement_probability: float = 0.18

    spin_clearance_laps: int = 2
    collision_clearance_laps: int = 3
    mechanical_clearance_laps: int = 2

    def validate(self) -> None:
        probabilities = (
            self.driver_error_rate, self.off_track_rate, self.spin_rate,
            self.mechanical_failure_rate, self.close_battle_collision_rate,
            self.spin_retirement_probability, self.collision_retirement_probability,
            self.mechanical_retirement_probability,
        )
        if any(not isfinite(x) or not 0 <= x <= 1 for x in probabilities):
            raise ValueError("V373 probabilities must be finite values in 0..1")
        positive = (
            self.close_battle_gap_s, self.worn_tyre_threshold,
            self.critical_tyre_threshold, self.high_engine_risk_threshold,
            self.critical_engine_risk_threshold, self.rain_risk_threshold,
            self.traffic_risk_threshold, self.driver_error_time_loss_min_s,
            self.driver_error_time_loss_max_s, self.off_track_time_loss_min_s,
            self.off_track_time_loss_max_s, self.spin_time_loss_min_s,
            self.spin_time_loss_max_s, self.collision_time_loss_min_s,
            self.collision_time_loss_max_s, self.mechanical_time_loss_min_s,
            self.mechanical_time_loss_max_s,
        )
        if any(not isfinite(x) or x <= 0 for x in positive):
            raise ValueError("V373 thresholds and time losses must be positive and finite")
        if not (
            self.worn_tyre_threshold < self.critical_tyre_threshold <= 1
            and self.high_engine_risk_threshold < self.critical_engine_risk_threshold <= 1
            and self.driver_error_time_loss_min_s <= self.driver_error_time_loss_max_s
            and self.off_track_time_loss_min_s <= self.off_track_time_loss_max_s
            and self.spin_time_loss_min_s <= self.spin_time_loss_max_s
            and self.collision_time_loss_min_s <= self.collision_time_loss_max_s
            and self.mechanical_time_loss_min_s <= self.mechanical_time_loss_max_s
        ):
            raise ValueError("V373 threshold ordering is invalid")
        if any(type(x) is not int or x < 1 for x in (
            self.spin_clearance_laps, self.collision_clearance_laps,
            self.mechanical_clearance_laps,
        )):
            raise ValueError("V373 clearance durations must be positive integer laps")


DEFAULT_THRESHOLDS_V373 = IncidentThresholdsV373()
DEFAULT_THRESHOLDS_V373.validate()


@dataclass(frozen=True)
class CarIncidentContextV373:
    car_id: str
    driver: str
    lap: int
    tyre_wear: float
    engine_risk: float
    crew_skill: int
    pace_variation_s: float
    rain_intensity: float
    traffic_intensity: float

    def validate(self) -> None:
        if not self.car_id.strip() or not self.driver.strip() or type(self.lap) is not int or self.lap < 1:
            raise ValueError("V373 incident context needs car, driver and positive lap")
        for name, value in (
            ("tyre_wear", self.tyre_wear), ("engine_risk", self.engine_risk),
            ("rain_intensity", self.rain_intensity), ("traffic_intensity", self.traffic_intensity),
        ):
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or not 0 <= value <= 1:
                raise ValueError(f"V373 {name} must be finite and in 0..1")
        if type(self.crew_skill) is not int or not 0 <= self.crew_skill <= 100:
            raise ValueError("V373 crew_skill must be an integer in 0..100")
        if isinstance(self.pace_variation_s, bool) or not isinstance(self.pace_variation_s, (int, float)) or not isfinite(self.pace_variation_s) or self.pace_variation_s < 0:
            raise ValueError("V373 pace variation must be finite and non-negative")


@dataclass(frozen=True)
class IncidentEventV373:
    incident_id: str
    lap: int
    kind: IncidentKindV373
    severity: IncidentSeverityV373
    car_ids: tuple[str, ...]
    driver_names: tuple[str, ...]
    time_loss_by_car_s: Mapping[str, float]
    responsible_car_ids: tuple[str, ...]
    penalty_by_car: Mapping[str, PenaltyKindV373]
    retirement_car_ids: tuple[str, ...]
    flag: RaceFlagV373
    safety_car_clearance_laps: int
    red_flag_required: bool
    reason: str
    damage_penalty_s_per_lap_by_car: Mapping[str, float] = None
    damage_laps_by_car: Mapping[str, int] = None


@dataclass(frozen=True)
class RaceControlDecisionV373:
    lap: int
    flag: RaceFlagV373
    safety_car_active: bool
    red_flag_active: bool
    restart_procedure: RestartProcedureV373
    reason: str
    incident_ids: tuple[str, ...]


@dataclass(frozen=True)
class PenaltyStateV373:
    warning_count: int = 0
    pending_time_penalty_s: float = 0.0
    pending_drive_through: bool = False
    pending_stop_go: bool = False
    remaining_green_laps: int = 0
    disqualified: bool = False


def _risk_multiplier(context: CarIncidentContextV373, thresholds: IncidentThresholdsV373) -> float:
    factor = 1.0
    if context.tyre_wear >= thresholds.critical_tyre_threshold:
        factor *= 2.0
    elif context.tyre_wear >= thresholds.worn_tyre_threshold:
        factor *= 1.45
    if context.engine_risk >= thresholds.critical_engine_risk_threshold:
        factor *= 1.8
    elif context.engine_risk >= thresholds.high_engine_risk_threshold:
        factor *= 1.35
    if context.rain_intensity >= thresholds.rain_risk_threshold:
        factor *= 1.0 + context.rain_intensity * 0.75
    if context.traffic_intensity >= thresholds.traffic_risk_threshold:
        factor *= 1.30
    factor *= 1.0 + (70 - context.crew_skill) * 0.003
    factor *= 1.0 + min(0.50, context.pace_variation_s * 0.10)
    return max(0.50, min(3.50, factor))


def _event(
    *,
    lap: int,
    kind: IncidentKindV373,
    severity: IncidentSeverityV373,
    contexts: tuple[CarIncidentContextV373, ...],
    time_loss: float,
    responsible: tuple[str, ...],
    penalties: Mapping[str, PenaltyKindV373],
    retirements: tuple[str, ...],
    flag: RaceFlagV373,
    clearance_laps: int,
    red_flag: bool,
    suffix: str,
    damage_penalty: Mapping[str, float] | None = None,
    damage_laps: Mapping[str, int] | None = None,
) -> IncidentEventV373:
    ids = tuple(context.car_id for context in contexts)
    return IncidentEventV373(
        incident_id=f"V373-{lap:03d}-{kind.value}-{suffix}",
        lap=lap, kind=kind, severity=severity, car_ids=ids,
        driver_names=tuple(context.driver for context in contexts),
        time_loss_by_car_s={car_id: round(time_loss, 3) for car_id in ids},
        responsible_car_ids=responsible,
        penalty_by_car=dict(penalties),
        retirement_car_ids=retirements,
        flag=flag, safety_car_clearance_laps=clearance_laps,
        red_flag_required=red_flag,
        reason={
            IncidentKindV373.DRIVER_ERROR: "Erreur de pilotage corrigée sans sortie de piste.",
            IncidentKindV373.OFF_TRACK: "Sortie de piste avec perte de temps et retour contrôlé.",
            IncidentKindV373.SPIN: "Tête-à-queue avec perte de temps et neutralisation.",
            IncidentKindV373.COLLISION: "Contact entre deux voitures en lutte.",
            IncidentKindV373.MECHANICAL_FAILURE: "Défaillance mécanique détectée pendant le tour.",
        }[kind],
        damage_penalty_s_per_lap_by_car=dict(damage_penalty or {}),
        damage_laps_by_car=dict(damage_laps or {}),
    )


def collision_penalties_v373(
    *, responsible_car_ids: tuple[str, ...],
    retirement_car_ids: tuple[str, ...],
    red_flag_required: bool = False,
) -> Mapping[str, PenaltyKindV373]:
    """Escalate one level when a responsible driver causes an opponent's retirement."""
    if not isinstance(responsible_car_ids, tuple) or not isinstance(retirement_car_ids, tuple):
        raise TypeError("collision responsibility and retirement IDs must be tuples")
    if type(red_flag_required) is not bool:
        raise TypeError("red_flag_required must be bool")
    if any(not isinstance(item, str) or not item for item in responsible_car_ids + retirement_car_ids):
        raise ValueError("collision car IDs must be non-empty strings")
    if len(set(responsible_car_ids)) != len(responsible_car_ids):
        raise ValueError("responsible car IDs must be unique")
    if len(set(retirement_car_ids)) != len(retirement_car_ids):
        raise ValueError("retirement car IDs must be unique")
    penalties: dict[str, PenaltyKindV373] = {}
    for car_id in responsible_car_ids:
        opponent_retired = any(other_id != car_id for other_id in retirement_car_ids)
        if red_flag_required or opponent_retired:
            penalties[car_id] = PenaltyKindV373.STOP_GO_10_SECONDS
        elif len(responsible_car_ids) == 1:
            penalties[car_id] = PenaltyKindV373.DRIVE_THROUGH
        else:
            penalties[car_id] = PenaltyKindV373.TIME_10_SECONDS
    return penalties


def generate_incidents_v373(
    *,
    lap: int,
    seed: int,
    cars: Sequence[CarIncidentContextV373],
    adjacent_gaps_s: Sequence[tuple[str, str, float]] = (),
    duel_pairs: Sequence[tuple[str, str]] = (),
    thresholds: IncidentThresholdsV373 = DEFAULT_THRESHOLDS_V373,
) -> tuple[IncidentEventV373, ...]:
    """Generate seeded incidents; collisions require an explicit active duel pair.

    adjacent_gaps_s is retained for compatibility and validation only. A lap-time
    gap never creates a duel or collision. The caller must pass duel_pairs from
    the validated overtaking/duel calculator when a two-car duel is active.
    """
    thresholds.validate()
    if type(lap) is not int or lap < 1 or type(seed) is not int:
        raise ValueError("V373 requires a positive lap and integer seed")
    if len(cars) != 18 or len({car.car_id for car in cars}) != 18:
        raise ValueError("V373 incident generation requires exactly 18 unique cars")
    for context in cars:
        context.validate()
        if context.lap != lap:
            raise ValueError("V373 context lap must match the incident lap")

    events: list[IncidentEventV373] = []
    by_id = {car.car_id: car for car in cars}
    for context in sorted(cars, key=lambda row: row.car_id):
        risk = _risk_multiplier(context, thresholds)
        rng = Random(f"{seed}:V373:{lap}:{context.car_id}")
        roll = rng.random()
        minor = thresholds.driver_error_rate * risk
        off_track = thresholds.off_track_rate * risk
        spin = thresholds.spin_rate * risk
        mechanical = thresholds.mechanical_failure_rate * risk
        if roll < minor:
            loss = rng.uniform(thresholds.driver_error_time_loss_min_s, thresholds.driver_error_time_loss_max_s)
            events.append(_event(
                lap=lap, kind=IncidentKindV373.DRIVER_ERROR, severity=IncidentSeverityV373.LIGHT,
                contexts=(context,), time_loss=loss, responsible=(context.car_id,),
                penalties={context.car_id: PenaltyKindV373.WARNING}, retirements=(),
                flag=RaceFlagV373.GREEN, clearance_laps=0, red_flag=False, suffix=context.car_id,
            ))
        elif roll < minor + off_track:
            loss = rng.uniform(thresholds.off_track_time_loss_min_s, thresholds.off_track_time_loss_max_s)
            events.append(_event(
                lap=lap, kind=IncidentKindV373.OFF_TRACK, severity=IncidentSeverityV373.MODERATE,
                contexts=(context,), time_loss=loss, responsible=(context.car_id,),
                penalties={context.car_id: PenaltyKindV373.TIME_5_SECONDS}, retirements=(),
                flag=RaceFlagV373.LOCAL_YELLOW, clearance_laps=0, red_flag=False, suffix=context.car_id,
            ))
        elif roll < minor + off_track + spin:
            loss = rng.uniform(thresholds.spin_time_loss_min_s, thresholds.spin_time_loss_max_s)
            retired = (context.car_id,) if rng.random() < thresholds.spin_retirement_probability * risk else ()
            events.append(_event(
                lap=lap, kind=IncidentKindV373.SPIN, severity=IncidentSeverityV373.SERIOUS,
                contexts=(context,), time_loss=loss, responsible=(context.car_id,),
                penalties={context.car_id: PenaltyKindV373.TIME_10_SECONDS}, retirements=retired,
                flag=RaceFlagV373.SAFETY_CAR, clearance_laps=thresholds.spin_clearance_laps,
                red_flag=False, suffix=context.car_id,
                damage_penalty={context.car_id: 0.25},
                damage_laps={context.car_id: 2},
            ))
        elif roll < minor + off_track + spin + mechanical:
            loss = rng.uniform(thresholds.mechanical_time_loss_min_s, thresholds.mechanical_time_loss_max_s)
            retired = (context.car_id,) if rng.random() < thresholds.mechanical_retirement_probability * risk else ()
            events.append(_event(
                lap=lap, kind=IncidentKindV373.MECHANICAL_FAILURE, severity=IncidentSeverityV373.SERIOUS,
                contexts=(context,), time_loss=loss, responsible=(), penalties={}, retirements=retired,
                flag=RaceFlagV373.SAFETY_CAR if retired else RaceFlagV373.LOCAL_YELLOW,
                clearance_laps=thresholds.mechanical_clearance_laps if retired else 0,
                red_flag=False, suffix=context.car_id,
                damage_penalty={context.car_id: 0.80},
                damage_laps={context.car_id: 4},
            ))

    # A collision can only be considered for a pair explicitly reported as
    # an active duel by the validated overtaking calculator. Lap-time proximity
    # alone is never evidence of a duel and cannot create an accident.
    normalized_duels: list[tuple[str, str]] = []
    for pair in duel_pairs:
        if not isinstance(pair, (tuple, list)) or len(pair) != 2:
            raise ValueError("V373 duel pair must contain exactly two car IDs")
        car_a, car_b = pair
        if not isinstance(car_a, str) or not isinstance(car_b, str) or not car_a or not car_b or car_a == car_b:
            raise ValueError("V373 duel pair requires two distinct non-empty car IDs")
        if car_a not in by_id or car_b not in by_id:
            raise ValueError("V373 duel pair references an unknown car")
        normalized_duels.append(tuple(sorted((car_a, car_b))))
    if len(set(normalized_duels)) != len(normalized_duels):
        raise ValueError("V373 duel pairs must be unique")

    for car_a, car_b in sorted(normalized_duels):
        rng = Random(f"{seed}:V373:{lap}:COLLISION:{car_a}:{car_b}")
        if rng.random() >= thresholds.close_battle_collision_rate:
            continue
        a, b = by_id[car_a], by_id[car_b]
        causal_errors = {
            car_id
            for event in events
            if event.kind is IncidentKindV373.DRIVER_ERROR
            for car_id in event.car_ids
        }
        pair_errors = tuple(car_id for car_id in (car_a, car_b) if car_id in causal_errors)
        if len(pair_errors) == 2:
            responsible = (car_a, car_b)
            penalties = {
                car_a: PenaltyKindV373.TIME_10_SECONDS,
                car_b: PenaltyKindV373.TIME_10_SECONDS,
            }
        elif len(pair_errors) == 1:
            guilty = pair_errors[0]
            responsible = (guilty,)
            penalties = {guilty: PenaltyKindV373.DRIVE_THROUGH}
        else:
            responsible = ()
            penalties = {}
        loss = rng.uniform(thresholds.collision_time_loss_min_s, thresholds.collision_time_loss_max_s)
        retirements = ()
        red_flag = False
        if rng.random() < 0.015:
            retirements = (car_a, car_b)
            red_flag = True
        elif rng.random() < thresholds.collision_retirement_probability:
            retirements = (car_a if rng.random() < 0.5 else car_b,)
        penalties = collision_penalties_v373(
            responsible_car_ids=responsible,
            retirement_car_ids=retirements,
            red_flag_required=red_flag,
        )
        events.append(_event(
            lap=lap, kind=IncidentKindV373.COLLISION,
            severity=IncidentSeverityV373.VERY_SEVERE if red_flag else IncidentSeverityV373.SEVERE,
            contexts=(a, b), time_loss=loss, responsible=responsible, penalties=penalties,
            retirements=retirements, flag=RaceFlagV373.RED if red_flag else RaceFlagV373.SAFETY_CAR,
            clearance_laps=thresholds.collision_clearance_laps, red_flag=red_flag,
            suffix=f"{car_a}-{car_b}",
            damage_penalty={car_a: 0.75, car_b: 0.75},
            damage_laps={car_a: 4, car_b: 4},
        ))
        break

    return tuple(events)


def decide_race_control_v373(
    *,
    lap: int,
    incidents: Sequence[IncidentEventV373],
    safety_car_until_lap: int,
    red_flag_until_lap: int,
    previous_safety_car_active: bool = False,
) -> RaceControlDecisionV373:
    if type(lap) is not int or lap < 1:
        raise ValueError("V373 race-control lap must be positive")
    if type(safety_car_until_lap) is not int or safety_car_until_lap < 0:
        raise ValueError("V373 Safety Car release lap must be non-negative")
    if type(red_flag_until_lap) is not int or red_flag_until_lap < 0:
        raise ValueError("V373 red-flag release lap must be non-negative")
    if type(previous_safety_car_active) is not bool:
        raise TypeError("V373 previous Safety Car state must be bool")
    if any(not isinstance(item, IncidentEventV373) or item.lap != lap for item in incidents):
        raise ValueError("V373 race-control incidents must belong to the current lap")
    ids = tuple(item.incident_id for item in incidents)
    red_now = any(item.red_flag_required for item in incidents) or lap <= red_flag_until_lap
    sc_until = max(
        [safety_car_until_lap]
        + [lap + item.safety_car_clearance_laps - 1 for item in incidents if item.safety_car_clearance_laps > 0]
    )
    sc_now = not red_now and lap <= sc_until
    if red_now:
        return RaceControlDecisionV373(
            lap, RaceFlagV373.RED, False, True,
            RestartProcedureV373.STANDING_GRID_START,
            "Drapeau rouge : arrêt complet et reprise par départ arrêté.", ids,
        )
    if sc_now:
        return RaceControlDecisionV373(
            lap, RaceFlagV373.DOUBLE_YELLOW, True, False,
            RestartProcedureV373.BEHIND_SAFETY_CAR,
            "Safety Car : zone d'incident en cours de sécurisation.", ids,
        )
    if previous_safety_car_active:
        local_yellow = any(item.flag is RaceFlagV373.LOCAL_YELLOW for item in incidents)
        restart_flag = RaceFlagV373.LOCAL_YELLOW if local_yellow else RaceFlagV373.GREEN
        restart_reason = (
            "Reprise après Safety Car derrière la voiture de sécurité ; jaune local maintenu."
            if local_yellow else
            "Reprise après Safety Car : départ lancé derrière la voiture de sécurité."
        )
        return RaceControlDecisionV373(
            lap, restart_flag, False, False,
            RestartProcedureV373.BEHIND_SAFETY_CAR,
            restart_reason, ids,
        )
    if any(item.flag is RaceFlagV373.LOCAL_YELLOW for item in incidents):
        return RaceControlDecisionV373(
            lap, RaceFlagV373.LOCAL_YELLOW, False, False,
            RestartProcedureV373.NORMAL_GREEN,
            "Jaune local : ralentissement et dépassement interdit dans le secteur.", ids,
        )
    return RaceControlDecisionV373(
        lap, RaceFlagV373.GREEN, False, False,
        RestartProcedureV373.NORMAL_GREEN,
        "Piste dégagée : course normale.", ids,
    )


def apply_penalty_v373(state: PenaltyStateV373, penalty: PenaltyKindV373) -> PenaltyStateV373:
    if not isinstance(state, PenaltyStateV373) or not isinstance(penalty, PenaltyKindV373):
        raise TypeError("V373 penalty state and kind are required")
    if penalty is PenaltyKindV373.WARNING:
        warnings = state.warning_count + 1
        triggered = warnings // 3 > state.warning_count // 3
        return PenaltyStateV373(
            warning_count=warnings,
            pending_time_penalty_s=state.pending_time_penalty_s + (5.0 if triggered else 0.0),
            pending_drive_through=state.pending_drive_through,
            pending_stop_go=state.pending_stop_go,
            remaining_green_laps=state.remaining_green_laps,
            disqualified=state.disqualified,
        )
    if penalty is PenaltyKindV373.TIME_5_SECONDS:
        return PenaltyStateV373(state.warning_count, state.pending_time_penalty_s + 5.0,
                                state.pending_drive_through, state.pending_stop_go,
                                state.remaining_green_laps, state.disqualified)
    if penalty is PenaltyKindV373.TIME_10_SECONDS:
        return PenaltyStateV373(state.warning_count, state.pending_time_penalty_s + 10.0,
                                state.pending_drive_through, state.pending_stop_go,
                                state.remaining_green_laps, state.disqualified)
    if penalty is PenaltyKindV373.DRIVE_THROUGH:
        return PenaltyStateV373(state.warning_count, state.pending_time_penalty_s,
                                True, state.pending_stop_go, 3, state.disqualified)
    if penalty is PenaltyKindV373.STOP_GO_10_SECONDS:
        return PenaltyStateV373(state.warning_count, state.pending_time_penalty_s,
                                state.pending_drive_through, True, 3, state.disqualified)
    return PenaltyStateV373(state.warning_count, state.pending_time_penalty_s,
                            state.pending_drive_through, state.pending_stop_go,
                            state.remaining_green_laps, True)


def advance_penalty_v373(
    state: PenaltyStateV373, *, green_lap: bool, pit_stop_served: bool = False
) -> PenaltyStateV373:
    if not isinstance(state, PenaltyStateV373):
        raise TypeError("V373 penalty state is required")
    if type(green_lap) is not bool or type(pit_stop_served) is not bool:
        raise TypeError("V373 penalty state flags must be bool")
    if state.disqualified:
        return state
    if pit_stop_served and (state.pending_drive_through or state.pending_stop_go):
        return PenaltyStateV373(state.warning_count, state.pending_time_penalty_s,
                                False, False, 0, False)
    remaining = state.remaining_green_laps
    if green_lap and remaining > 0:
        remaining -= 1
    disqualified = remaining == 0 and state.remaining_green_laps > 0
    return PenaltyStateV373(state.warning_count, state.pending_time_penalty_s,
                            state.pending_drive_through, state.pending_stop_go,
                            remaining, disqualified)


SAFETY_CAR_GAP_RETENTION_V373 = 0.35
SAFETY_CAR_MINIMUM_GAP_S_V373 = 0.25
STANDING_GRID_RESTART_GAP_S_V373 = 0.25


def safety_car_order_adjustments_v373(
    *, car_order: tuple[str, ...], crossing_times_s: Mapping[str, float],
) -> Mapping[str, float]:
    """Return per-car lap-time additions that preserve order and a 0.25 s gap."""
    if not isinstance(car_order, tuple) or len(set(car_order)) != len(car_order):
        raise ValueError("car_order must be a tuple of unique car IDs")
    if not isinstance(crossing_times_s, Mapping):
        raise TypeError("crossing_times_s must be a mapping")
    adjustments: dict[str, float] = {}
    previous_crossing: float | None = None
    for car_id in car_order:
        if car_id not in crossing_times_s:
            raise ValueError(f"missing crossing time for {car_id}")
        crossing = crossing_times_s[car_id]
        if isinstance(crossing, bool) or not isinstance(crossing, (int, float)) or not isfinite(crossing):
            raise ValueError("crossing times must be finite numbers")
        addition = 0.0 if previous_crossing is None else max(
            0.0, previous_crossing + SAFETY_CAR_MINIMUM_GAP_S_V373 - float(crossing)
        )
        adjustments[car_id] = addition
        previous_crossing = float(crossing) + addition
    return adjustments


def safety_car_compression_adjustment_v373(
    *, gap_before_s: float, current_crossing_gap_s: float,
    car_lap_time_s: float, leader_lap_time_s: float,
) -> float:
    """Return a non-negative lap-time reduction that bunches cars without passing the leader."""
    values = (gap_before_s, current_crossing_gap_s, car_lap_time_s, leader_lap_time_s)
    if any(isinstance(value, bool) or not isinstance(value, (int, float))
           or not isfinite(value) or value < 0 for value in values):
        raise ValueError("V373 Safety Car compression inputs must be finite and non-negative")
    target_gap = max(
        SAFETY_CAR_MINIMUM_GAP_S_V373,
        gap_before_s * SAFETY_CAR_GAP_RETENTION_V373,
    )
    gap_reduction = max(0.0, current_crossing_gap_s - target_gap)
    lap_time_headroom = max(0.0, car_lap_time_s - leader_lap_time_s)
    return min(gap_reduction, lap_time_headroom)


def time_penalty_due_at_pit_v373(state: PenaltyStateV373) -> float:
    if not isinstance(state, PenaltyStateV373):
        raise TypeError("V373 penalty state is required")
    return state.pending_time_penalty_s


__all__ = [
    "IncidentKindV373", "IncidentSeverityV373", "PenaltyKindV373",
    "RaceFlagV373", "RestartProcedureV373", "IncidentThresholdsV373",
    "DEFAULT_THRESHOLDS_V373", "CarIncidentContextV373", "IncidentEventV373",
    "RaceControlDecisionV373", "PenaltyStateV373", "generate_incidents_v373",
    "decide_race_control_v373", "apply_penalty_v373", "advance_penalty_v373",
    "time_penalty_due_at_pit_v373", "SAFETY_CAR_GAP_RETENTION_V373",
    "SAFETY_CAR_MINIMUM_GAP_S_V373", "STANDING_GRID_RESTART_GAP_S_V373",
    "safety_car_compression_adjustment_v373", "safety_car_order_adjustments_v373",
]
