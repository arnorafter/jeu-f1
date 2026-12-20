"""V126 — production incident-to-Safety-Car decision contract.

This module is an integration boundary, not a gameplay probability model.
Incident generation and the Safety Car decision policy must be supplied by
the caller. No historical archive, QA seed generator, threshold, probability,
or default gameplay rule is consulted here.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Sequence

from f1_integrated_race_engine_v91 import (
    RaceCarV91, RaceConfigV91, RaceResultV91, RaceStandingV91,
)
from f1_event_driven_race_engine_v101 import simulate_event_driven_race_v101


@dataclass(frozen=True)
class IncidentObservationV126:
    """A factual incident observation produced during the current simulation."""

    incident_id: str
    lap: int
    incident_type: str
    involved_car_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class IncidentFrameV126:
    """All incident observations made available at one lap boundary."""

    lap: int
    incidents: tuple[IncidentObservationV126, ...]


@dataclass(frozen=True)
class SafetyCarContextV126:
    lap: int
    race_laps: int
    previous_safety_car_active: bool
    incidents: IncidentFrameV126
    previous_standings: tuple[RaceStandingV91, ...]


@dataclass(frozen=True)
class SafetyCarDecisionV126:
    """Explicit policy output; the policy owner defines the sporting criteria."""

    active: bool
    reason: str
    incident_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class SafetyCarDecisionRecordV126:
    lap: int
    active: bool
    reason: str
    incident_ids: tuple[str, ...]


@dataclass(frozen=True)
class IncidentDrivenRaceResultV126:
    race: RaceResultV91
    incident_frames: tuple[IncidentFrameV126, ...]
    decisions: tuple[SafetyCarDecisionRecordV126, ...]
    note: str


IncidentSourceV126 = Callable[
    [int, tuple[RaceStandingV91, ...]],
    Sequence[IncidentObservationV126],
]
SafetyCarPolicyV126 = Callable[[SafetyCarContextV126], SafetyCarDecisionV126]


def run_incident_driven_race_v126(
    cars: Sequence[RaceCarV91],
    config: RaceConfigV91,
    *,
    incident_source: IncidentSourceV126,
    safety_car_policy: SafetyCarPolicyV126,
) -> IncidentDrivenRaceResultV126:
    """Run V101 with incident observations and an explicit caller-owned policy.

    Both dependencies are mandatory. The incident source is called once at
    every lap boundary and can derive new observations from the live simulation
    snapshot. The policy decides the Safety Car state for that lap. This adapter
    deliberately does not define how incidents arise or which incidents warrant
    a Safety Car; those gameplay rules require a separately approved policy.
    """
    if not callable(incident_source) or not callable(safety_car_policy):
        raise TypeError("V126 requires callable incident_source and safety_car_policy")

    known_car_ids = {car.car_id for car in cars}
    frames: list[IncidentFrameV126] = []
    decisions: list[SafetyCarDecisionRecordV126] = []
    previous_active = False

    def event_source(lap: int, previous_snapshot: tuple[RaceStandingV91, ...]) -> bool:
        nonlocal previous_active
        raw_incidents = tuple(incident_source(lap, previous_snapshot))
        ids: set[str] = set()
        for incident in raw_incidents:
            if not isinstance(incident, IncidentObservationV126):
                raise TypeError("V126 incident_source must return IncidentObservationV126 items")
            if incident.lap != lap:
                raise ValueError("V126 incident lap must match the current simulation lap")
            if not incident.incident_id.strip() or incident.incident_id in ids:
                raise ValueError("V126 incident IDs must be non-empty and unique per lap")
            if not incident.incident_type.strip():
                raise ValueError("V126 incident_type must be non-empty")
            if any(car_id not in known_car_ids for car_id in incident.involved_car_ids):
                raise ValueError("V126 incident references an unknown car")
            ids.add(incident.incident_id)

        frame = IncidentFrameV126(lap=lap, incidents=raw_incidents)
        context = SafetyCarContextV126(
            lap=lap,
            race_laps=config.race_laps,
            previous_safety_car_active=previous_active,
            incidents=frame,
            previous_standings=tuple(previous_snapshot),
        )
        decision = safety_car_policy(context)
        if not isinstance(decision, SafetyCarDecisionV126):
            raise TypeError("V126 policy must return SafetyCarDecisionV126")
        if not isinstance(decision.active, bool):
            raise TypeError("V126 Safety Car decision active must be boolean")
        if not decision.reason.strip():
            raise ValueError("V126 Safety Car decision requires an explicit reason")
        unknown_incident_ids = set(decision.incident_ids) - ids
        if unknown_incident_ids:
            raise ValueError("V126 decision references incidents outside the current lap")

        frames.append(frame)
        decisions.append(SafetyCarDecisionRecordV126(
            lap=lap,
            active=decision.active,
            reason=decision.reason,
            incident_ids=tuple(decision.incident_ids),
        ))
        previous_active = decision.active
        return decision.active

    race = simulate_event_driven_race_v101(cars, config, event_source)
    return IncidentDrivenRaceResultV126(
        race=race,
        incident_frames=tuple(frames),
        decisions=tuple(decisions),
        note=(
            "V126 routes live incident observations and an explicitly supplied "
            "Safety Car policy into V101. It defines no incident-generation "
            "probability, threshold, duration, or gameplay rule; no policy is "
            "enabled by default."
        ),
    )


__all__ = [
    "IncidentObservationV126",
    "IncidentFrameV126",
    "SafetyCarContextV126",
    "SafetyCarDecisionV126",
    "SafetyCarDecisionRecordV126",
    "IncidentDrivenRaceResultV126",
    "IncidentSourceV126",
    "SafetyCarPolicyV126",
    "run_incident_driven_race_v126",
]
