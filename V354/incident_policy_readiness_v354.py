"""V354 — machine-readable readiness gate for incidents and Safety Car.

This module records only the qualitative scope already approved in the project
tracker and the technical capabilities demonstrated by earlier versions. It
does not invent probabilities, severity thresholds, incident consequences,
Safety Car duration, or restart behavior.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class RequirementStatus(str, Enum):
    APPROVED_QUALITATIVE = "APPROVED_QUALITATIVE"
    TECHNICAL_BRIDGE_EXISTS = "TECHNICAL_BRIDGE_EXISTS"
    NOT_SPECIFIED = "NOT_SPECIFIED"
    EXPLICITLY_EXCLUDED = "EXPLICITLY_EXCLUDED"


@dataclass(frozen=True)
class RequirementV354:
    requirement_id: str
    area: str
    approved_scope: str
    status: RequirementStatus
    production_blocker: bool
    evidence: str


@dataclass(frozen=True)
class ReadinessReportV354:
    requirements: tuple[RequirementV354, ...]
    ready_for_production: bool
    blockers: tuple[str, ...]


_REQUIREMENTS = (
    RequirementV354(
        "INC-01", "incidents",
        "Erreurs graduées, sorties de piste, tête-à-queue et abandon.",
        RequirementStatus.APPROVED_QUALITATIVE, True,
        "Suivi projet F1, tâche 59 ; V126/V127 provide injection contracts only.",
    ),
    RequirementV354(
        "INC-02", "incidents",
        "Incidents spectaculaires rares.",
        RequirementStatus.APPROVED_QUALITATIVE, True,
        "Suivi projet F1, tâche 59; no operational definition or frequency target.",
    ),
    RequirementV354(
        "INC-03", "incidents",
        "Probabilities/frequency by incident type and relevant race context.",
        RequirementStatus.NOT_SPECIFIED, True,
        "No validated numeric rates or deterministic trigger thresholds found.",
    ),
    RequirementV354(
        "INC-04", "incidents",
        "Severity levels and their sporting/physical consequences.",
        RequirementStatus.NOT_SPECIFIED, True,
        "No validated mapping from error/off-track/spin to time loss, damage or retirement.",
    ),
    RequirementV354(
        "SC-01", "safety_car",
        "Safety Car triggered according to incidents or debris.",
        RequirementStatus.APPROVED_QUALITATIVE, True,
        "Suivi projet F1, task 60; V126/V127 require caller-owned policy.",
    ),
    RequirementV354(
        "SC-02", "safety_car",
        "Incident/debris-to-deployment decision criteria.",
        RequirementStatus.NOT_SPECIFIED, True,
        "No validated incident classes, thresholds or debris trigger policy.",
    ),
    RequirementV354(
        "SC-03", "safety_car",
        "Field regrouping and reduced tyre temperatures.",
        RequirementStatus.APPROVED_QUALITATIVE, True,
        "Task 60; V87 has an abstract state machine; V91 accepts a lap-level Safety Car flag. Physical queue compression/restart is not integrated.",
    ),
    RequirementV354(
        "SC-04", "safety_car",
        "Deployment duration, call-in conditions and restart procedure.",
        RequirementStatus.NOT_SPECIFIED, True,
        "V98/V102 accept explicit intervals/plans; no production duration or release policy is approved.",
    ),
    RequirementV354(
        "SC-05", "safety_car",
        "Physical queue formation, speed, order, restart and overtaking release.",
        RequirementStatus.NOT_SPECIFIED, True,
        "V87 state machine is not a physical 18-car queue implementation in V91.",
    ),
    RequirementV354(
        "SC-06", "safety_car",
        "Virtual Safety Car.",
        RequirementStatus.EXPLICITLY_EXCLUDED, False,
        "Project rule: Safety Car only; VSC excluded.",
    ),
    RequirementV354(
        "TECH-01", "technical",
        "Live previous-lap standings, physics ledger and pit context.",
        RequirementStatus.TECHNICAL_BRIDGE_EXISTS, False,
        "V127 passes validated 18-car previous-lap context to caller-owned incident and Safety Car policies.",
    ),
    RequirementV354(
        "DATA-01", "historical evidence",
        "Observed Safety Car intervals for comparison, not direct gameplay replay.",
        RequirementStatus.TECHNICAL_BRIDGE_EXISTS, False,
        "V124: 2024 archive contains 7 explicit physical Safety Car windows across 5 GPs and 16 corresponding sessions; VSC excluded.",
    ),
)


def incident_safety_car_readiness_v354() -> ReadinessReportV354:
    """Return blockers without assigning any unapproved production values."""
    requirements = _REQUIREMENTS
    blockers = tuple(
        item.requirement_id for item in requirements
        if item.production_blocker
        and item.status in {
            RequirementStatus.APPROVED_QUALITATIVE,
            RequirementStatus.NOT_SPECIFIED,
        }
    )
    return ReadinessReportV354(
        requirements=requirements,
        ready_for_production=not blockers,
        blockers=blockers,
    )


__all__ = [
    "RequirementStatus",
    "RequirementV354",
    "ReadinessReportV354",
    "incident_safety_car_readiness_v354",
]
