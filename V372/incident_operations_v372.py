"""V372 operational helpers for mechanical retirements and race-control notices."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional

from incident_safety_car_rules_v372 import PenaltyDecisionV372


class MechanicalDisposition(str, Enum):
    CONTINUE_TO_PITS = "CONTINUE_TO_PITS"
    RETIRE_IN_SAFE_LOCATION = "RETIRE_IN_SAFE_LOCATION"


def mechanical_failure_disposition_v372(
    *, can_reach_pits_safely: bool, repair_possible_at_pits: bool
) -> MechanicalDisposition:
    """A failure may be repaired only in the pits; otherwise retire safely."""
    if not isinstance(can_reach_pits_safely, bool) or not isinstance(repair_possible_at_pits, bool):
        raise TypeError("mechanical assessment flags must be bool")
    if can_reach_pits_safely and repair_possible_at_pits:
        return MechanicalDisposition.CONTINUE_TO_PITS
    return MechanicalDisposition.RETIRE_IN_SAFE_LOCATION


def repair_may_be_attempted_v372(*, at_pits: bool, repair_possible: bool) -> bool:
    if not isinstance(at_pits, bool) or not isinstance(repair_possible, bool):
        raise TypeError("repair assessment flags must be bool")
    return at_pits and repair_possible


@dataclass(frozen=True)
class StewardDecisionRecordV372:
    decision_id: str
    lap: int
    driver_ids: tuple[str, ...]
    decision: str
    reason: str
    penalties: tuple[PenaltyDecisionV372, ...] = ()


def append_steward_decision_history_v372(
    history: tuple[StewardDecisionRecordV372, ...],
    record: StewardDecisionRecordV372,
) -> tuple[StewardDecisionRecordV372, ...]:
    """Append-only in-memory history; existing records are never replaced."""
    if not isinstance(history, tuple) or any(
        not isinstance(item, StewardDecisionRecordV372) for item in history
    ):
        raise TypeError("history must be a tuple of V372 decision records")
    if not isinstance(record, StewardDecisionRecordV372):
        raise TypeError("record must be StewardDecisionRecordV372")
    if not isinstance(record.decision_id, str) or not record.decision_id.strip():
        raise ValueError("decision_id must be non-empty")
    if any(item.decision_id == record.decision_id for item in history):
        raise ValueError("decision_id already exists; history is append-only")
    if isinstance(record.lap, bool) or not isinstance(record.lap, int) or record.lap < 1:
        raise ValueError("lap must be a positive integer")
    if not isinstance(record.driver_ids, tuple) or any(
        not isinstance(driver_id, str) or not driver_id.strip()
        for driver_id in record.driver_ids
    ):
        raise ValueError("driver_ids must be a tuple of non-empty strings")
    if not isinstance(record.decision, str) or not record.decision.strip():
        raise ValueError("decision must be non-empty")
    if not isinstance(record.reason, str) or not record.reason.strip():
        raise ValueError("reason must be non-empty")
    return history + (record,)


def format_decision_banner_v372(record: StewardDecisionRecordV372) -> str:
    if not isinstance(record, StewardDecisionRecordV372):
        raise TypeError("record must be StewardDecisionRecordV372")
    drivers = ", ".join(record.driver_ids)
    penalty_text = ", ".join(
        penalty.kind.value for penalty in record.penalties
    ) or "NO PENALTY"
    return (
        f"DIRECTION DE COURSE — {record.decision} — {drivers} — "
        f"{record.reason} — {penalty_text}"
    )


def format_warning_banner_v372(
    *, driver_id: str, reason: str, warning_count: int
) -> str:
    if not isinstance(driver_id, str) or not driver_id.strip():
        raise ValueError("driver_id must be non-empty")
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("reason must be non-empty")
    if isinstance(warning_count, bool) or not isinstance(warning_count, int) or warning_count < 1:
        raise ValueError("warning_count must be a positive integer")
    return (
        f"AVERTISSEMENT — {driver_id} — {reason} — "
        f"AVERTISSEMENTS : {warning_count}"
    )


def penalty_deadline_expired_v372(
    *, remaining_green_laps: int, penalty_served: bool
) -> bool:
    if isinstance(remaining_green_laps, bool) or not isinstance(remaining_green_laps, int) or remaining_green_laps < 0:
        raise ValueError("remaining_green_laps must be a non-negative integer")
    if not isinstance(penalty_served, bool):
        raise TypeError("penalty_served must be bool")
    return remaining_green_laps == 0 and not penalty_served


def disqualification_required_v372(
    *, is_drive_through_or_stop_go: bool,
    remaining_green_laps: int,
    penalty_served: bool,
    safety_car_active: bool = False,
    red_flag_active: bool = False,
) -> bool:
    """Disqualify only after the suspended three-green-lap service window expires."""
    if not all(isinstance(value, bool) for value in (
        is_drive_through_or_stop_go, penalty_served, safety_car_active, red_flag_active
    )):
        raise TypeError("penalty and neutralization flags must be bool")
    if safety_car_active or red_flag_active:
        return False
    return (
        is_drive_through_or_stop_go
        and penalty_deadline_expired_v372(
            remaining_green_laps=remaining_green_laps,
            penalty_served=penalty_served,
        )
    )


__all__ = [
    "MechanicalDisposition", "mechanical_failure_disposition_v372",
    "repair_may_be_attempted_v372", "StewardDecisionRecordV372",
    "append_steward_decision_history_v372", "format_decision_banner_v372",
    "format_warning_banner_v372", "penalty_deadline_expired_v372",
    "disqualification_required_v372",
]
