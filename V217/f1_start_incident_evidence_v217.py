"""V217 — evidence-only register for externally observed race-start incidents.

The approved task-54 scope includes possible start incidents, but no complete
incident taxonomy, probability model, consequence matrix or penalty mapping has
been validated. V217 therefore records explicit observations without generating,
classifying, escalating or penalizing them.
"""
from __future__ import annotations

from collections.abc import Sequence as SequenceABC
from dataclasses import dataclass
from math import isfinite
from typing import Sequence

from f1_start_procedure_v210 import StartProcedureResultV210
from f1_starting_grid_v187 import StartingGridV187


@dataclass(frozen=True)
class StartIncidentObservationV217:
    event_id: str
    event_code: str
    occurred_at_s: float
    affected_car_ids: tuple[str, ...]
    source: str
    details: str = ""


@dataclass(frozen=True)
class StartIncidentRegisterV217:
    grid_car_ids: tuple[str, ...]
    lights_out_timestamp_s: float
    observations: tuple[StartIncidentObservationV217, ...]
    incident_policy_status: str
    effects_applied: bool
    provenance: str


def record_start_incidents_v217(
    grid: StartingGridV187,
    expected_car_ids: Sequence[str],
    start_procedure: StartProcedureResultV210,
    observations: Sequence[StartIncidentObservationV217],
) -> StartIncidentRegisterV217:
    """Validate and retain supplied incident facts; deliberately apply no effects."""
    ids = tuple(expected_car_ids)
    grid.validate(ids)
    grid_order = tuple(
        slot.car_id for slot in sorted(grid.slots, key=lambda slot: slot.position)
    )
    if grid_order != ids:
        raise ValueError("V217 expected car IDs must match the exact starting-grid order")

    assessments = tuple(start_procedure.car_assessments)
    assessment_ids = tuple(row.car_id for row in assessments)
    if len(assessment_ids) != 18 or len(set(assessment_ids)) != 18 or set(assessment_ids) != set(ids):
        raise ValueError("V217 start procedure must contain the exact 18 grid cars")

    lights_out = float(start_procedure.signal.lights_out_timestamp_s)
    if not isfinite(lights_out) or lights_out < 0:
        raise ValueError("V217 lights-out timestamp must be finite and non-negative")

    seen_event_ids: set[str] = set()
    normalized: list[StartIncidentObservationV217] = []
    for item in observations:
        if not isinstance(item, StartIncidentObservationV217):
            raise ValueError("V217 observations must use StartIncidentObservationV217")
        if not isinstance(item.event_id, str) or not item.event_id.strip():
            raise ValueError("V217 event_id must be non-empty")
        if item.event_id in seen_event_ids:
            raise ValueError("V217 event IDs must be unique")
        seen_event_ids.add(item.event_id)

        if not isinstance(item.event_code, str) or not item.event_code.strip():
            raise ValueError("V217 event_code must be non-empty")
        if isinstance(item.occurred_at_s, bool) or not isinstance(item.occurred_at_s, (int, float)):
            raise ValueError("V217 incident timestamp must be numeric, not bool or text")
        timestamp = float(item.occurred_at_s)
        if not isfinite(timestamp) or timestamp < 0:
            raise ValueError("V217 incident timestamp must be finite and non-negative")
        if not isinstance(item.source, str) or not item.source.strip():
            raise ValueError("V217 incident source must be non-empty")
        if not isinstance(item.details, str):
            raise ValueError("V217 incident details must be text")

        if isinstance(item.affected_car_ids, (str, bytes)) or not isinstance(item.affected_car_ids, SequenceABC):
            raise ValueError("V217 affected_car_ids must be a sequence of car IDs")
        car_ids = tuple(item.affected_car_ids)
        if len(set(car_ids)) != len(car_ids):
            raise ValueError("V217 affected car IDs must not contain duplicates")
        if not set(car_ids).issubset(set(ids)):
            raise ValueError("V217 affected car IDs must belong to the exact 18-car grid")
        normalized.append(StartIncidentObservationV217(
            event_id=item.event_id,
            event_code=item.event_code,
            occurred_at_s=timestamp,
            affected_car_ids=tuple(car_id for car_id in ids if car_id in set(car_ids)),
            source=item.source,
            details=item.details,
        ))

    normalized.sort(key=lambda item: (item.occurred_at_s, item.event_id))
    return StartIncidentRegisterV217(
        grid_car_ids=ids,
        lights_out_timestamp_s=lights_out,
        observations=tuple(normalized),
        incident_policy_status="OBSERVATIONS_RECORDED_NO_VALIDATED_EFFECT_POLICY",
        effects_applied=False,
        provenance="EXPLICIT_EXTERNAL_INCIDENT_EVIDENCE_NO_SYNTHETIC_INCIDENTS",
    )


__all__ = [
    "StartIncidentObservationV217",
    "StartIncidentRegisterV217",
    "record_start_incidents_v217",
]
