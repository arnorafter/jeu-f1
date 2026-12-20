"""V125 — read-only historical Safety Car candidates for QA/statistics.

IMPORTANT: V124 archive events are test/reference data only. This module
intentionally exposes no conversion to V98 plans, V102 inputs or V103 rounds.
Historical lap numbers must never be replayed as game events.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping


@dataclass(frozen=True)
class HistoricalSafetyCarSampleV125:
    gp: str
    source_session_key: str
    incident_id: str
    deploy_lap: int
    call_in_lap: int
    race_laps: int
    duration_laps: int


def load_historical_safety_car_samples_v125(
    reference: Mapping[str, Any],
) -> tuple[HistoricalSafetyCarSampleV125, ...]:
    """Load complete V124 observations as immutable QA samples only."""
    if reference.get("schema") != "jeu-f1-safety-car-reference-v124":
        raise ValueError("V125 requires a V124 Safety Car reference document")
    samples = []
    for round_data in reference.get("grand_prix", []):
        gp = round_data.get("gp")
        for session in round_data.get("sessions", []):
            session_key = str(session.get("session_key", ""))
            race_laps = session.get("race_laps")
            if type(race_laps) is not int or race_laps < 2:
                continue
            for window in session.get("safety_car_windows", []):
                start = window.get("start_lap")
                end = window.get("end_lap")
                incident_id = window.get("incident_id")
                if (
                    not isinstance(gp, str) or not gp
                    or type(start) is not int or type(end) is not int
                    or not isinstance(incident_id, str) or not incident_id
                    or not (1 <= start < end <= race_laps)
                ):
                    continue
                samples.append(HistoricalSafetyCarSampleV125(
                    gp=gp,
                    source_session_key=session_key,
                    incident_id=incident_id,
                    deploy_lap=start,
                    call_in_lap=end,
                    race_laps=race_laps,
                    duration_laps=end - start + 1,
                ))
    return tuple(samples)


__all__ = ["HistoricalSafetyCarSampleV125", "load_historical_safety_car_samples_v125"]
