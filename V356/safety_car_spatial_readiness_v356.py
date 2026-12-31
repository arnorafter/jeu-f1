"""V356 — fail-closed readiness audit for physical Safety Car geometry.

This audit reports whether a V91 standing schema contains the spatial inputs
needed for a physical queue model. It deliberately does not estimate or invent
track positions, Safety Car speed, gaps, compression, or restart behavior.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class SpatialReadinessV356:
    ready: bool
    available_fields: tuple[str, ...]
    missing_semantics: tuple[str, ...]
    conclusion: str


# Semantic requirements, not assumptions about future field names.
REQUIRED_SPATIAL_SEMANTICS = (
    "per-car position along the circuit in metres",
    "per-car timestamp for that position",
    "Safety Car position and timestamp",
    "Safety Car speed or an approved speed schedule",
    "circuit geometry / distance reference",
)


def audit_spatial_readiness_v356(available_fields: Iterable[str]) -> SpatialReadinessV356:
    fields = tuple(sorted({str(field) for field in available_fields}))
    # No current V91 field encodes any of the spatial semantics above.
    missing = REQUIRED_SPATIAL_SEMANTICS
    return SpatialReadinessV356(
        ready=False,
        available_fields=fields,
        missing_semantics=missing,
        conclusion=(
            "BLOCKED: available V91 standings expose lap progress and elapsed "
            "time, not spatial telemetry or an approved Safety Car motion model."
        ),
    )
