"""V220 — strict identifier typing before incident preflight delegation."""
from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from f1_incident_preflight_v219 import (
    run_formation_race_with_incidents_v219,
    validate_incident_input_v219,
)
from f1_start_incident_evidence_v217 import StartIncidentObservationV217


def validate_incident_identifiers_v220(
    expected_car_ids: Sequence[str],
    observations: Sequence[StartIncidentObservationV217],
) -> tuple[StartIncidentObservationV217, ...]:
    """Reject malformed identifier types as ValueError, then retain V219 checks."""
    if isinstance(expected_car_ids, (str, bytes)) or not isinstance(expected_car_ids, Sequence):
        raise ValueError("V220 expected_car_ids must be a sequence of strings")
    ids = tuple(expected_car_ids)
    if any(not isinstance(car_id, str) or not car_id.strip() for car_id in ids):
        raise ValueError("V220 every grid car ID must be a non-empty string")
    if len(ids) != 18 or len(set(ids)) != 18:
        raise ValueError("V220 requires the exact 18 unique grid car IDs")
    if isinstance(observations, (str, bytes)) or not isinstance(observations, Sequence):
        raise ValueError("V220 observations must be a sequence")
    for item in observations:
        if not isinstance(item, StartIncidentObservationV217):
            raise ValueError("V220 observations must use StartIncidentObservationV217")
        affected = item.affected_car_ids
        if isinstance(affected, (str, bytes)) or not isinstance(affected, Sequence):
            raise ValueError("V220 affected car IDs must be a sequence of strings")
        if any(not isinstance(car_id, str) or not car_id.strip() for car_id in affected):
            raise ValueError("V220 every affected car ID must be a non-empty string")
    return validate_incident_input_v219(ids, observations)


def run_formation_race_with_incidents_v220(
    *args: Any,
    incident_observations=(),
    **kwargs: Any,
):
    """Apply strict identifier validation, then delegate the unchanged V219 race."""
    ids = kwargs.get("expected_car_ids")
    if ids is None:
        raise ValueError("V220 expected_car_ids is required")
    checked = validate_incident_identifiers_v220(ids, incident_observations)
    return run_formation_race_with_incidents_v219(
        *args, incident_observations=checked, **kwargs
    )


__all__ = [
    "validate_incident_identifiers_v220",
    "run_formation_race_with_incidents_v220",
]
