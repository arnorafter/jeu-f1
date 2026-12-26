"""V219 — reject malformed incident evidence before running a full race."""
from __future__ import annotations

from collections.abc import Sequence as SequenceABC
from math import isfinite
from typing import Sequence

from f1_start_incident_evidence_v217 import StartIncidentObservationV217
from f1_incident_aware_race_orchestration_v218 import (
    IncidentAwareRaceResultV218,
    run_formation_race_with_incidents_v218,
)


def validate_incident_input_v219(
    expected_car_ids: Sequence[str],
    observations: Sequence[StartIncidentObservationV217],
) -> tuple[StartIncidentObservationV217, ...]:
    """Validate caller-supplied evidence without running physics or inventing events."""
    ids = tuple(expected_car_ids)
    if len(ids) != 18 or len(set(ids)) != 18:
        raise ValueError("V219 requires the exact 18 unique grid car IDs")
    if isinstance(observations, (str, bytes)) or not isinstance(observations, SequenceABC):
        raise ValueError("V219 observations must be a sequence")
    seen: set[str] = set()
    normalized = []
    for item in observations:
        if not isinstance(item, StartIncidentObservationV217):
            raise ValueError("V219 observations must use StartIncidentObservationV217")
        if not isinstance(item.event_id, str) or not item.event_id.strip():
            raise ValueError("V219 event_id must be non-empty")
        if item.event_id in seen:
            raise ValueError("V219 event IDs must be unique")
        seen.add(item.event_id)
        if not isinstance(item.event_code, str) or not item.event_code.strip():
            raise ValueError("V219 event_code must be non-empty")
        if isinstance(item.occurred_at_s, bool) or not isinstance(item.occurred_at_s, (int, float)):
            raise ValueError("V219 incident timestamp must be numeric, not bool or text")
        timestamp = float(item.occurred_at_s)
        if not isfinite(timestamp) or timestamp < 0:
            raise ValueError("V219 incident timestamp must be finite and non-negative")
        if not isinstance(item.source, str) or not item.source.strip():
            raise ValueError("V219 incident source must be non-empty")
        if not isinstance(item.details, str):
            raise ValueError("V219 incident details must be text")
        if isinstance(item.affected_car_ids, (str, bytes)) or not isinstance(item.affected_car_ids, SequenceABC):
            raise ValueError("V219 affected_car_ids must be a sequence of car IDs")
        affected = tuple(item.affected_car_ids)
        if len(set(affected)) != len(affected):
            raise ValueError("V219 affected car IDs must not contain duplicates")
        if not set(affected).issubset(set(ids)):
            raise ValueError("V219 affected car IDs must belong to the exact 18-car grid")
        normalized.append(StartIncidentObservationV217(
            event_id=item.event_id, event_code=item.event_code,
            occurred_at_s=timestamp,
            affected_car_ids=tuple(car_id for car_id in ids if car_id in set(affected)),
            source=item.source, details=item.details,
        ))
    return tuple(sorted(normalized, key=lambda row: (row.occurred_at_s, row.event_id)))


def run_formation_race_with_incidents_v219(*args, incident_observations=(), **kwargs) -> IncidentAwareRaceResultV218:
    """Preflight evidence, then delegate unchanged sporting execution to V218."""
    ids = kwargs.get("expected_car_ids")
    if ids is None:
        raise ValueError("V219 expected_car_ids is required")
    checked = validate_incident_input_v219(ids, incident_observations)
    return run_formation_race_with_incidents_v218(
        *args, incident_observations=checked, **kwargs
    )


__all__ = ["validate_incident_input_v219", "run_formation_race_with_incidents_v219"]
