"""V127 — full live race context for incident generation and Safety Car policy.

V127 is an additive adapter over V101 and V126. It exposes the previous
completed lap's standings, physical ledger and pit events to a caller-owned
incident source, then routes the caller-owned Safety Car decision into V101.
It defines no incident probability, trigger threshold, duration or default
gameplay policy. Historical archives and V125 QA scenarios are not imported.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Sequence

from f1_integrated_race_engine_v91 import (
    RaceCarV91,
    RaceConfigV91,
    RaceResultV91,
    RaceStandingV91,
    PhysicsLedgerV91,
    PitEventV91,
)
from f1_event_driven_race_engine_v101 import simulate_event_driven_race_v101
from f1_incident_driven_safety_car_v126 import (
    IncidentObservationV126,
    IncidentFrameV126,
    SafetyCarDecisionV126,
    SafetyCarDecisionRecordV126,
)


@dataclass(frozen=True)
class SafetyCarContextV127:
    """Policy input enriched with the previous lap's actual physical outputs."""

    lap: int
    race_laps: int
    previous_safety_car_active: bool
    incidents: IncidentFrameV126
    previous_standings: tuple[RaceStandingV91, ...]
    previous_physics_ledger: tuple[PhysicsLedgerV91, ...]
    previous_pit_events: tuple[PitEventV91, ...]


@dataclass(frozen=True)
class IncidentDrivenRaceResultV127:
    race: RaceResultV91
    incident_frames: tuple[IncidentFrameV126, ...]
    decisions: tuple[SafetyCarDecisionRecordV126, ...]
    note: str


IncidentSourceV127 = Callable[
    [
        int,
        tuple[RaceStandingV91, ...],
        tuple[PhysicsLedgerV91, ...],
        tuple[PitEventV91, ...],
    ],
    Sequence[IncidentObservationV126],
]
SafetyCarPolicyV127 = Callable[[SafetyCarContextV127], SafetyCarDecisionV126]


def run_incident_driven_race_v127(
    cars: Sequence[RaceCarV91],
    config: RaceConfigV91,
    *,
    incident_source: IncidentSourceV127,
    safety_car_policy: SafetyCarPolicyV127,
) -> IncidentDrivenRaceResultV127:
    """Run V101 with full previous-lap context and an explicit caller policy.

    At the start of lap N, the incident source receives only completed outputs
    from lap N-1. Lap 1 therefore receives empty snapshots. The source and policy
    remain mandatory; V127 supplies plumbing, not sporting decisions.
    """
    if not callable(incident_source) or not callable(safety_car_policy):
        raise TypeError("V127 requires callable incident_source and safety_car_policy")

    known_car_ids = {car.car_id for car in cars}
    frames: list[IncidentFrameV126] = []
    decisions: list[SafetyCarDecisionRecordV126] = []
    previous_active = False

    def event_context_source(
        lap: int,
        previous_standings: tuple[RaceStandingV91, ...],
        previous_physics_ledger: tuple[PhysicsLedgerV91, ...],
        previous_pit_events: tuple[PitEventV91, ...],
    ) -> bool:
        nonlocal previous_active
        expected_count = 0 if lap == 1 else len(cars)
        if (
            len(previous_standings) != expected_count
            or len(previous_physics_ledger) != expected_count
        ):
            raise ValueError("V127 requires a complete previous-lap snapshot for every car")
        if any(row.lap != lap - 1 for row in previous_standings):
            raise ValueError("V127 standings snapshot contains a future or stale lap")
        if any(row.lap != lap - 1 for row in previous_physics_ledger):
            raise ValueError("V127 physics ledger contains a future or stale lap")
        if any(row.lap != lap - 1 for row in previous_pit_events):
            raise ValueError("V127 pit events contain a future or stale lap")

        raw_incidents = tuple(
            incident_source(
                lap,
                tuple(previous_standings),
                tuple(previous_physics_ledger),
                tuple(previous_pit_events),
            )
        )
        ids: set[str] = set()
        for incident in raw_incidents:
            if not isinstance(incident, IncidentObservationV126):
                raise TypeError(
                    "V127 incident_source must return IncidentObservationV126 items"
                )
            if incident.lap != lap:
                raise ValueError("V127 incident lap must match the current simulation lap")
            if not incident.incident_id.strip() or incident.incident_id in ids:
                raise ValueError("V127 incident IDs must be non-empty and unique per lap")
            if not incident.incident_type.strip():
                raise ValueError("V127 incident_type must be non-empty")
            if any(car_id not in known_car_ids for car_id in incident.involved_car_ids):
                raise ValueError("V127 incident references an unknown car")
            ids.add(incident.incident_id)

        frame = IncidentFrameV126(lap=lap, incidents=raw_incidents)
        context = SafetyCarContextV127(
            lap=lap,
            race_laps=config.race_laps,
            previous_safety_car_active=previous_active,
            incidents=frame,
            previous_standings=tuple(previous_standings),
            previous_physics_ledger=tuple(previous_physics_ledger),
            previous_pit_events=tuple(previous_pit_events),
        )
        decision = safety_car_policy(context)
        if not isinstance(decision, SafetyCarDecisionV126):
            raise TypeError("V127 policy must return SafetyCarDecisionV126")
        if not isinstance(decision.active, bool):
            raise TypeError("V127 Safety Car decision active must be boolean")
        if not decision.reason.strip():
            raise ValueError("V127 Safety Car decision requires an explicit reason")
        if set(decision.incident_ids) - ids:
            raise ValueError("V127 decision references incidents outside the current lap")

        frames.append(frame)
        decisions.append(
            SafetyCarDecisionRecordV126(
                lap=lap,
                active=decision.active,
                reason=decision.reason,
                incident_ids=tuple(decision.incident_ids),
            )
        )
        previous_active = decision.active
        return decision.active

    race = simulate_event_driven_race_v101(
        cars, config, event_context_source=event_context_source
    )
    return IncidentDrivenRaceResultV127(
        race=race,
        incident_frames=tuple(frames),
        decisions=tuple(decisions),
        note=(
            "V127 supplies previous-lap standings, physical ledger and pit events "
            "to caller-owned incident and Safety Car policies. It defines no "
            "probability, threshold, duration or default gameplay rule."
        ),
    )


__all__ = [
    "SafetyCarContextV127",
    "IncidentDrivenRaceResultV127",
    "IncidentSourceV127",
    "SafetyCarPolicyV127",
    "run_incident_driven_race_v127",
]
