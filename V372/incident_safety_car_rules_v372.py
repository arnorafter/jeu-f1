"""V372 — approved incident, stewarding and Safety Car rules.

Only user-approved rules are encoded. Unspecified telemetry thresholds remain
explicit inputs/classifications; this module does not invent physics thresholds.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class TrackHazardClass(str, Enum):
    CLEAR = "CLEAR"
    LOCAL_LIMITED = "LOCAL_LIMITED"
    HIGH_DANGER = "HIGH_DANGER"
    RED_FLAG_REQUIRED = "RED_FLAG_REQUIRED"


class TrackFlag(str, Enum):
    GREEN = "GREEN"
    LOCAL_YELLOW = "LOCAL_YELLOW"
    DOUBLE_YELLOW = "DOUBLE_YELLOW"
    RED = "RED"


class RestartProcedure(str, Enum):
    STANDING_GRID_START = "STANDING_GRID_START"
    BEHIND_SAFETY_CAR = "BEHIND_SAFETY_CAR"


@dataclass(frozen=True)
class NeutralizationDecisionV372:
    flag: TrackFlag
    safety_car_required: bool
    race_stopped: bool
    restart_procedure: Optional[RestartProcedure]
    speed_reduction_required: bool
    overtaking_prohibited_in_affected_sector: bool
    reason: str


def decide_neutralization_v372(
    hazard: TrackHazardClass,
    *,
    weather_only: bool = False,
) -> NeutralizationDecisionV372:
    """Map an already-classified track hazard to the approved race-control state."""
    if not isinstance(hazard, TrackHazardClass):
        raise TypeError("hazard must be TrackHazardClass")
    if not isinstance(weather_only, bool):
        raise TypeError("weather_only must be bool")
    if weather_only and hazard is TrackHazardClass.RED_FLAG_REQUIRED:
        raise ValueError("weather alone cannot trigger a red flag")

    if hazard is TrackHazardClass.CLEAR:
        return NeutralizationDecisionV372(
            TrackFlag.GREEN, False, False, None, False, False, "No active track hazard."
        )
    if hazard is TrackHazardClass.LOCAL_LIMITED:
        return NeutralizationDecisionV372(
            TrackFlag.LOCAL_YELLOW, False, False, None, True, True,
            "Localized limited danger; no Safety Car."
        )
    if hazard is TrackHazardClass.HIGH_DANGER:
        return NeutralizationDecisionV372(
            TrackFlag.DOUBLE_YELLOW, True, False,
            RestartProcedure.BEHIND_SAFETY_CAR, True, True,
            "High danger: double yellow and automatic Safety Car."
        )
    return NeutralizationDecisionV372(
        TrackFlag.RED, False, True, RestartProcedure.STANDING_GRID_START, True, True,
        "Race must stop for safety or rescue intervention."
    )


def safety_car_can_withdraw_v372(*, track_safe: bool) -> bool:
    """No minimum lap count: withdraw only once the incident area is safe."""
    if not isinstance(track_safe, bool):
        raise TypeError("track_safe must be bool")
    return track_safe


def can_overtake_under_safety_car_v372(
    *, race_control_repositioning_authorized: bool = False
) -> bool:
    """Overtaking is prohibited except for explicit race-control repositioning."""
    if not isinstance(race_control_repositioning_authorized, bool):
        raise TypeError("authorization must be bool")
    return race_control_repositioning_authorized


@dataclass(frozen=True)
class SafetyCarRestartPlanV372:
    restart_procedure: RestartProcedure
    scheduled_finish_lap: int
    restart_lap: int
    target_finish_lap: int
    extension_granted: bool
    extension_already_used: bool
    additional_extension_allowed: bool
    green_laps_required_after_restart: int


def plan_safety_car_restart_v372(
    *,
    scheduled_finish_lap: int,
    restart_lap: int,
    extension_already_used: bool = False,
    existing_extension_target_lap: Optional[int] = None,
) -> SafetyCarRestartPlanV372:
    """Apply the one-time final-three-lap extension rule.

    If fewer than three scheduled laps remain at the restart, the first such
    restart receives three green racing laps (target = restart_lap + 3).
    A later Safety Car does not grant another three-lap extension. The initial
    extension target is preserved. The separate prohibition on finishing under
    Safety Car remains a race-control constraint; the terminal overlap case is
    explicitly listed as unresolved rather than silently extending fuel.
    """
    for name, value in (
        ("scheduled_finish_lap", scheduled_finish_lap),
        ("restart_lap", restart_lap),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be a positive integer")
    if restart_lap > scheduled_finish_lap:
        if not extension_already_used:
            raise ValueError("restart_lap cannot exceed scheduled finish before extension")
    if not isinstance(extension_already_used, bool):
        raise TypeError("extension_already_used must be bool")

    remaining = scheduled_finish_lap - restart_lap
    if extension_already_used:
        if (
            isinstance(existing_extension_target_lap, bool)
            or not isinstance(existing_extension_target_lap, int)
            or existing_extension_target_lap < restart_lap
        ):
            raise ValueError("existing extension target is required after extension has been used")
        target = existing_extension_target_lap
        green_laps = max(0, target - restart_lap)
        return SafetyCarRestartPlanV372(
            RestartProcedure.BEHIND_SAFETY_CAR,
            scheduled_finish_lap,
            restart_lap,
            target,
            False,
            True,
            False,
            green_laps,
        )

    grant = remaining < 3
    target = restart_lap + 3 if grant else scheduled_finish_lap
    return SafetyCarRestartPlanV372(
        RestartProcedure.BEHIND_SAFETY_CAR,
        scheduled_finish_lap,
        restart_lap,
        target,
        grant,
        False,
        False,
        max(0, target - restart_lap),
    )


def race_may_finish_v372(*, safety_car_active: bool) -> bool:
    """A chequered-flag finish is not allowed while the Safety Car is active."""
    if not isinstance(safety_car_active, bool):
        raise TypeError("safety_car_active must be bool")
    return not safety_car_active


class PenaltySeverity(str, Enum):
    LIGHT = "LIGHT"
    MODERATE = "MODERATE"
    SERIOUS = "SERIOUS"
    SEVERE = "SEVERE"
    VERY_SEVERE = "VERY_SEVERE"


class PenaltyKind(str, Enum):
    WARNING = "WARNING"
    TIME_5_SECONDS = "TIME_5_SECONDS"
    TIME_10_SECONDS = "TIME_10_SECONDS"
    DRIVE_THROUGH = "DRIVE_THROUGH"
    STOP_GO_10_SECONDS = "STOP_GO_10_SECONDS"


@dataclass(frozen=True)
class PenaltyDecisionV372:
    kind: PenaltyKind
    time_seconds: int
    must_be_served: bool
    service_deadline_green_laps: Optional[int]


def penalty_for_severity_v372(severity: PenaltySeverity) -> PenaltyDecisionV372:
    if not isinstance(severity, PenaltySeverity):
        raise TypeError("severity must be PenaltySeverity")
    mapping = {
        PenaltySeverity.LIGHT: (PenaltyKind.WARNING, 0, False, None),
        PenaltySeverity.MODERATE: (PenaltyKind.TIME_5_SECONDS, 5, False, None),
        PenaltySeverity.SERIOUS: (PenaltyKind.TIME_10_SECONDS, 10, False, None),
        PenaltySeverity.SEVERE: (PenaltyKind.DRIVE_THROUGH, 0, True, 3),
        PenaltySeverity.VERY_SEVERE: (PenaltyKind.STOP_GO_10_SECONDS, 10, True, 3),
    }
    kind, seconds, served, deadline = mapping[severity]
    return PenaltyDecisionV372(kind, seconds, served, deadline)


def warning_penalty_due_v372(
    *, warning_count: int, five_second_warning_penalty_already_applied: bool = False
) -> bool:
    """Three warnings trigger one 5-second penalty; no unapproved reset rule."""
    if isinstance(warning_count, bool) or not isinstance(warning_count, int) or warning_count < 0:
        raise ValueError("warning_count must be a non-negative integer")
    if not isinstance(five_second_warning_penalty_already_applied, bool):
        raise TypeError("penalty-applied marker must be bool")
    return warning_count >= 3 and not five_second_warning_penalty_already_applied


def time_penalty_disposition_v372(*, can_serve_at_next_pit_stop: bool) -> str:
    if not isinstance(can_serve_at_next_pit_stop, bool):
        raise TypeError("can_serve_at_next_pit_stop must be bool")
    return "SERVE_AT_NEXT_PIT_STOP" if can_serve_at_next_pit_stop else "ADD_TO_FINAL_TIME"


def penalty_deadline_laps_to_decrement_v372(
    *, remaining_green_laps: int, safety_car_active: bool, red_flag_active: bool
) -> int:
    """SC and red flag suspend the three-green-lap serving deadline."""
    if isinstance(remaining_green_laps, bool) or not isinstance(remaining_green_laps, int) or remaining_green_laps < 0:
        raise ValueError("remaining_green_laps must be a non-negative integer")
    if not isinstance(safety_car_active, bool) or not isinstance(red_flag_active, bool):
        raise TypeError("neutralization states must be bool")
    if safety_car_active or red_flag_active:
        return remaining_green_laps
    return max(0, remaining_green_laps - 1)


def accumulated_time_penalty_seconds_v372(penalties: tuple[PenaltyDecisionV372, ...]) -> int:
    """Sum only 5/10-second time penalties, not a pit-served Stop & Go."""
    if not isinstance(penalties, tuple):
        raise TypeError("penalties must be a tuple")
    if any(not isinstance(item, PenaltyDecisionV372) for item in penalties):
        raise TypeError("all penalties must be PenaltyDecisionV372")
    return sum(
        item.time_seconds
        for item in penalties
        if item.kind in {PenaltyKind.TIME_5_SECONDS, PenaltyKind.TIME_10_SECONDS}
    )


class RuleBreach(str, Enum):
    DEFENSIVE_ZIGZAG = "DEFENSIVE_ZIGZAG"
    UNSAFE_RETURN_TO_RACING_LINE = "UNSAFE_RETURN_TO_RACING_LINE"
    MOVED_UNDER_BRAKING_AGAINST_COMMITTED_ATTACKER = "MOVED_UNDER_BRAKING_AGAINST_COMMITTED_ATTACKER"
    FAILED_TO_LEAVE_RACING_SPACE = "FAILED_TO_LEAVE_RACING_SPACE"
    FORCED_OPPONENT_OFF_TRACK = "FORCED_OPPONENT_OFF_TRACK"
    UNSAFE_REJOIN = "UNSAFE_REJOIN"
    OFF_TRACK_OVERTAKE_NOT_RETURNED_IN_TIME = "OFF_TRACK_OVERTAKE_NOT_RETURNED_IN_TIME"


class CollisionOutcome(str, Enum):
    RACING_INCIDENT = "RACING_INCIDENT"
    DRIVER_A_RESPONSIBLE = "DRIVER_A_RESPONSIBLE"
    DRIVER_B_RESPONSIBLE = "DRIVER_B_RESPONSIBLE"
    SHARED_RESPONSIBILITY = "SHARED_RESPONSIBILITY"


@dataclass(frozen=True)
class DriverIncidentEvidenceV372:
    """Causally relevant breaches classified from replay/telemetry evidence."""
    driver_id: str
    causal_breaches: tuple[RuleBreach, ...]
    penalty_severity: Optional[PenaltySeverity] = None
    caused_opponent_retirement: bool = False


@dataclass(frozen=True)
class CollisionDecisionV372:
    outcome: CollisionOutcome
    driver_a_responsible: bool
    driver_b_responsible: bool
    driver_a_penalty: Optional[PenaltyDecisionV372]
    driver_b_penalty: Optional[PenaltyDecisionV372]
    retirement_aggravation_review_required: bool
    appeal_allowed: bool


def adjudicate_collision_v372(
    driver_a: DriverIncidentEvidenceV372,
    driver_b: DriverIncidentEvidenceV372,
) -> CollisionDecisionV372:
    """Determine sole/shared/no fault from already-classified causal breaches."""
    for evidence in (driver_a, driver_b):
        if not isinstance(evidence, DriverIncidentEvidenceV372):
            raise TypeError("collision evidence must use DriverIncidentEvidenceV372")
        if not isinstance(evidence.driver_id, str) or not evidence.driver_id.strip():
            raise ValueError("driver_id must be a non-empty string")
        if not isinstance(evidence.causal_breaches, tuple):
            raise TypeError("causal_breaches must be a tuple")
        if any(not isinstance(breach, RuleBreach) for breach in evidence.causal_breaches):
            raise TypeError("unknown rule breach")
        if evidence.causal_breaches and not isinstance(evidence.penalty_severity, PenaltySeverity):
            raise ValueError("a responsible driver requires an individually classified penalty severity")
        if not isinstance(evidence.caused_opponent_retirement, bool):
            raise TypeError("caused_opponent_retirement must be bool")

    a_fault = bool(driver_a.causal_breaches)
    b_fault = bool(driver_b.causal_breaches)
    if a_fault and b_fault:
        outcome = CollisionOutcome.SHARED_RESPONSIBILITY
    elif a_fault:
        outcome = CollisionOutcome.DRIVER_A_RESPONSIBLE
    elif b_fault:
        outcome = CollisionOutcome.DRIVER_B_RESPONSIBLE
    else:
        outcome = CollisionOutcome.RACING_INCIDENT

    return CollisionDecisionV372(
        outcome=outcome,
        driver_a_responsible=a_fault,
        driver_b_responsible=b_fault,
        driver_a_penalty=penalty_for_severity_v372(driver_a.penalty_severity) if a_fault else None,
        driver_b_penalty=penalty_for_severity_v372(driver_b.penalty_severity) if b_fault else None,
        retirement_aggravation_review_required=(
            (a_fault and driver_a.caused_opponent_retirement)
            or (b_fault and driver_b.caused_opponent_retirement)
        ),
        appeal_allowed=False,
    )


@dataclass(frozen=True)
class OffTrackOvertakeStateV372:
    decision_notified_lap: int
    position_returned_lap: Optional[int]


def off_track_overtake_penalty_due_v372(state: OffTrackOvertakeStateV372, *, current_lap: int) -> bool:
    if not isinstance(state, OffTrackOvertakeStateV372):
        raise TypeError("state must be OffTrackOvertakeStateV372")
    if any(isinstance(v, bool) or not isinstance(v, int) or v < 1 for v in (state.decision_notified_lap, current_lap)):
        raise ValueError("lap numbers must be positive integers")
    if state.position_returned_lap is not None:
        if isinstance(state.position_returned_lap, bool) or not isinstance(state.position_returned_lap, int):
            raise ValueError("position_returned_lap must be an integer or None")
        if state.position_returned_lap < state.decision_notified_lap:
            raise ValueError("position_returned_lap cannot precede the decision")
        if state.position_returned_lap > current_lap:
            raise ValueError("position_returned_lap cannot be in the future")
        if state.position_returned_lap <= state.decision_notified_lap + 2:
            return False
    return current_lap > state.decision_notified_lap + 2


class InvestigationComplexity(str, Enum):
    OBVIOUS = "OBVIOUS"
    STANDARD = "STANDARD"
    COMPLEX = "COMPLEX"


def investigation_deadline_laps_v372(*, complexity: InvestigationComplexity) -> int:
    """Immediate when obvious, normally one lap, two laps maximum if complex."""
    if not isinstance(complexity, InvestigationComplexity):
        raise TypeError("complexity must be InvestigationComplexity")
    return {
        InvestigationComplexity.OBVIOUS: 0,
        InvestigationComplexity.STANDARD: 1,
        InvestigationComplexity.COMPLEX: 2,
    }[complexity]


def defensive_move_is_illegal_v372(
    *, defensive_direction_changes: int, unsafe_return_to_racing_line: bool
) -> bool:
    """One defensive move is allowed; a safe return to line is not a second defence."""
    if isinstance(defensive_direction_changes, bool) or not isinstance(defensive_direction_changes, int) or defensive_direction_changes < 0:
        raise ValueError("defensive_direction_changes must be a non-negative integer")
    if not isinstance(unsafe_return_to_racing_line, bool):
        raise TypeError("unsafe_return_to_racing_line must be bool")
    return defensive_direction_changes > 1 or unsafe_return_to_racing_line


@dataclass(frozen=True)
class CornerSpaceDecisionV372:
    space_must_be_left: bool
    position_must_be_conceded: bool
    both_cars_may_continue_side_by_side: bool


def corner_space_duty_v372(
    *, inside_attacker_significantly_engaged_before_apex: bool
) -> CornerSpaceDecisionV372:
    if not isinstance(inside_attacker_significantly_engaged_before_apex, bool):
        raise TypeError("engagement evidence must be bool")
    engaged = inside_attacker_significantly_engaged_before_apex
    return CornerSpaceDecisionV372(
        space_must_be_left=engaged,
        position_must_be_conceded=False,
        both_cars_may_continue_side_by_side=engaged,
    )


def collision_investigation_banner_v372() -> str:
    return "INCIDENT UNDER INVESTIGATION"


def decision_is_final_v372() -> bool:
    return True


__all__ = [
    "TrackHazardClass", "TrackFlag", "RestartProcedure",
    "NeutralizationDecisionV372", "decide_neutralization_v372",
    "safety_car_can_withdraw_v372", "can_overtake_under_safety_car_v372",
    "SafetyCarRestartPlanV372", "plan_safety_car_restart_v372",
    "race_may_finish_v372", "PenaltySeverity", "PenaltyKind",
    "PenaltyDecisionV372", "penalty_for_severity_v372",
    "warning_penalty_due_v372", "time_penalty_disposition_v372",
    "penalty_deadline_laps_to_decrement_v372",
    "accumulated_time_penalty_seconds_v372", "RuleBreach",
    "InvestigationComplexity", "defensive_move_is_illegal_v372",
    "CornerSpaceDecisionV372", "corner_space_duty_v372",
    "CollisionOutcome", "DriverIncidentEvidenceV372", "CollisionDecisionV372",
    "adjudicate_collision_v372", "OffTrackOvertakeStateV372",
    "off_track_overtake_penalty_due_v372", "investigation_deadline_laps_v372",
    "collision_investigation_banner_v372", "decision_is_final_v372",
]
