"""V371 — integrity audit for the existing V354 production-readiness report.

This additive audit checks internal consistency only. It does not define incident
rates, severity, Safety Car triggers, duration, or restart rules.
"""
from __future__ import annotations

from typing import Any

from incident_policy_readiness_v354 import (
    ReadinessReportV354,
    RequirementStatus,
)


def audit_incident_readiness_v371(report: ReadinessReportV354) -> dict[str, Any]:
    """Return deterministic integrity findings; raise on contradictory reports."""
    if not isinstance(report, ReadinessReportV354):
        raise TypeError("report must be a V354 ReadinessReportV354")

    requirements = report.requirements
    ids = [item.requirement_id for item in requirements]
    if any(not isinstance(value, str) or not value.strip() for value in ids):
        raise ValueError("requirement identifiers must be non-empty strings")
    if len(ids) != len(set(ids)):
        raise ValueError("requirement identifiers must be unique")

    allowed_statuses = set(RequirementStatus)
    for item in requirements:
        if item.status not in allowed_statuses:
            raise ValueError(f"unknown status for {item.requirement_id}")
        if not isinstance(item.evidence, str) or not item.evidence.strip():
            raise ValueError(f"missing evidence for {item.requirement_id}")
        if item.status in {
            RequirementStatus.EXPLICITLY_EXCLUDED,
            RequirementStatus.TECHNICAL_BRIDGE_EXISTS,
        } and item.production_blocker:
            raise ValueError(
                f"{item.requirement_id}: excluded/technical-only item cannot be a production blocker"
            )

    expected_blockers = tuple(
        item.requirement_id
        for item in requirements
        if item.production_blocker
        and item.status in {
            RequirementStatus.APPROVED_QUALITATIVE,
            RequirementStatus.NOT_SPECIFIED,
        }
    )
    if report.blockers != expected_blockers:
        raise ValueError("V354 blocker list does not match requirement-level blocker flags")
    if report.ready_for_production is not (not expected_blockers):
        raise ValueError("V354 readiness flag contradicts the blocker list")

    return {
        "version": "V371",
        "source_version": "V354",
        "audit_status": "PASS",
        "requirement_count": len(requirements),
        "blocker_ids": list(expected_blockers),
        "blocker_count": len(expected_blockers),
        "production_ready": not expected_blockers,
        "policy_values_added": False,
        "historical_evidence_promoted_to_policy": False,
        "vsc_enabled": False,
        "decision": "PRESERVE_V354_GATE; NO_UNAPPROVED_INCIDENT_OR_SAFETY_CAR_POLICY",
    }


__all__ = ["audit_incident_readiness_v371"]
