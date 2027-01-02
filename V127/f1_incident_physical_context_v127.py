"""V127 — expose the previous lap's physical state to incident decisions.

This is an additive data-context adapter. It adds no incident probabilities,
trigger thresholds, retirement rules, Safety Car durations or sporting rules.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Sequence

from f1_integrated_race_engine_v91 import (
    RaceCarV91, RaceConfigV91, RaceResultV91, RaceStandingV91,
    PhysicsLedgerV91, PitEventV91,
)
from f1_event_driven_race_engine_v101 import simulate_event_driven_race_v101


@dataclass(frozen=True)
class RaceLapContextV127:
    lap: int
    race_laps: int
    previous_safety_car_active: bool
    previous_standings: tuple[RaceStandingV91, ...]
    previous_physics_ledger: tuple[PhysicsLedgerV91, ...]
    previous_pit_events: tuple[PitEventV91, ...]


@dataclass(frozen=True)
class IncidentObservationV127:
    incident_id: str
    lap: int
    incident_type: str
    involved_car_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class IncidentFrameV127:
    lap: int
    incidents: tuple[IncidentObservationV127, ...]


@dataclass(frozen=True)
class SafetyCarPolicyContextV127:
    race_state: RaceLapContextV127
    incidents: IncidentFrameV127


@dataclass(frozen=True)
class SafetyCarDecisionV127:
    active: bool
    reason: str
    incident_ids: tuple[str, ...] = ()
    restart_laps: int = 0


@dataclass(frozen=True)
class SafetyCarDecisionRecordV127:
    lap: int
    active: bool
    reason: str
    incident_ids: tuple[str, ...]


@dataclass(frozen=True)
class IncidentDrivenRaceResultV127:
    race: RaceResultV91
    lap_contexts: tuple[RaceLapContextV127, ...]
    incident_frames: tuple[IncidentFrameV127, ...]
    decisions: tuple[SafetyCarDecisionRecordV127, ...]
    note: str


IncidentSourceV127 = Callable[
    [RaceLapContextV127], Sequence[IncidentObservationV127]
]
SafetyCarPolicyV127 = Callable[
    [SafetyCarPolicyContextV127], SafetyCarDecisionV127
]


def run_incident_driven_race_v127(
    cars: Sequence[RaceCarV91],
    config: RaceConfigV91,
    *,
    incident_source: IncidentSourceV127,
    safety_car_policy: SafetyCarPolicyV127,
) -> IncidentDrivenRaceResultV127:
    """Run V101 with complete previous-lap standings, physics and pit context.

    The incident source and Safety Car policy are mandatory caller-owned
    dependencies. V127 validates and transports their decisions but does not
    define how incidents occur or when a Safety Car is warranted.
    """
    if not callable(incident_source) or not callable(safety_car_policy):
        raise TypeError("V127 requires callable incident_source and safety_car_policy")

    car_ids = [car.car_id for car in cars]
    if any(not isinstance(car_id, str) or not car_id.strip() for car_id in car_ids):
        raise ValueError("V127 race car IDs must be non-empty strings")
    if len(set(car_ids)) != len(car_ids):
        raise ValueError("V127 race car IDs must be unique")
    known_car_ids = set(car_ids)
    contexts: list[RaceLapContextV127] = []
    frames: list[IncidentFrameV127] = []
    decisions: list[SafetyCarDecisionRecordV127] = []
    previous_active = False

    def event_context_source(
        lap: int,
        previous_standings: tuple[RaceStandingV91, ...],
        previous_physics_ledger: tuple[PhysicsLedgerV91, ...],
        previous_pit_events: tuple[PitEventV91, ...],
    ) -> bool:
        nonlocal previous_active
        context = RaceLapContextV127(
            lap=lap,
            race_laps=config.race_laps,
            previous_safety_car_active=previous_active,
            previous_standings=previous_standings,
            previous_physics_ledger=previous_physics_ledger,
            previous_pit_events=previous_pit_events,
        )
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

        # A complete row count is not enough: reject duplicate, missing or
        # mismatched car identities before incident logic consumes the snapshot.
        # Lap 1 has no previous-lap rows; all race cars are expected from lap 2 onward.
        expected_ids = set() if lap == 1 else known_car_ids
        standings_ids = {row.car_id for row in previous_standings}
        ledger_ids = {row.car_id for row in previous_physics_ledger}
        if len(standings_ids) != expected_count or standings_ids != expected_ids:
            raise ValueError("V127 standings snapshot must contain each race car exactly once")
        if len(ledger_ids) != expected_count or ledger_ids != expected_ids:
            raise ValueError("V127 physics ledger must contain each race car exactly once")
        if standings_ids != ledger_ids:
            raise ValueError("V127 standings and physics ledger car identities must match")
        if any(event.car_id not in expected_ids for event in previous_pit_events):
            raise ValueError("V127 pit events reference an unknown car")
        if len({event.car_id for event in previous_pit_events}) != len(previous_pit_events):
            raise ValueError("V127 previous-lap pit events contain duplicate car entries")

        raw_incidents = tuple(incident_source(context))
        incident_ids: set[str] = set()
        for incident in raw_incidents:
            if not isinstance(incident, IncidentObservationV127):
                raise TypeError("V127 incident_source must return IncidentObservationV127 items")
            if incident.lap != lap:
                raise ValueError("V127 incident lap must match the current simulation lap")
            if (
                not isinstance(incident.incident_id, str)
                or not incident.incident_id.strip()
                or incident.incident_id in incident_ids
            ):
                raise ValueError("V127 incident IDs must be non-empty and unique per lap")
            if not isinstance(incident.incident_type, str) or not incident.incident_type.strip():
                raise ValueError("V127 incident_type must be non-empty")
            if not isinstance(incident.involved_car_ids, tuple):
                raise TypeError("V127 incident involved_car_ids must be a tuple")
            if any(not isinstance(car_id, str) or not car_id.strip()
                   for car_id in incident.involved_car_ids):
                raise ValueError("V127 incident car IDs must be non-empty strings")
            if len(set(incident.involved_car_ids)) != len(incident.involved_car_ids):
                raise ValueError("V127 incident car IDs must be unique")
            if any(car_id not in known_car_ids for car_id in incident.involved_car_ids):
                raise ValueError("V127 incident references an unknown car")
            incident_ids.add(incident.incident_id)

        frame = IncidentFrameV127(lap=lap, incidents=raw_incidents)
        decision = safety_car_policy(SafetyCarPolicyContextV127(context, frame))
        if not isinstance(decision, SafetyCarDecisionV127):
            raise TypeError("V127 safety_car_policy must return SafetyCarDecisionV127")
        if type(decision.active) is not bool:
            raise ValueError("V127 Safety Car decision active state must be boolean")
        if not isinstance(decision.restart_laps, int) or decision.restart_laps not in (0, 3):
            raise ValueError("V127 restart_laps must be 0 or exactly 3")
        if not isinstance(decision.reason, str) or not decision.reason.strip():
            raise ValueError("V127 Safety Car decision requires an explicit reason")
        if not isinstance(decision.incident_ids, tuple):
            raise TypeError("V127 decision incident_ids must be a tuple")
        if any(not isinstance(item, str) or not item.strip()
               for item in decision.incident_ids):
            raise ValueError("V127 decision incident IDs must be non-empty strings")
        if len(set(decision.incident_ids)) != len(decision.incident_ids):
            raise ValueError("V127 decision incident IDs must be unique")
        unknown_incidents = set(decision.incident_ids) - incident_ids
        if unknown_incidents:
            raise ValueError("V127 decision references incidents outside the current lap")

        contexts.append(context)
        frames.append(frame)
        decisions.append(SafetyCarDecisionRecordV127(
            lap=lap,
            active=decision.active,
            reason=decision.reason,
            incident_ids=tuple(decision.incident_ids),
        ))
        previous_active = decision.active
        return decision

    race = simulate_event_driven_race_v101(
        cars, config, event_context_source=event_context_source
    )

    # Close the control-to-physics loop: each lap's explicit Safety Car
    # decision must be reflected by all 18 physical ledger rows for that lap.
    decisions_by_lap = {item.lap: item.active for item in decisions}
    ledger_by_lap: dict[int, list[PhysicsLedgerV91]] = {}
    for row in race.physics_ledger:
        ledger_by_lap.setdefault(row.lap, []).append(row)
    simulated_laps = max(ledger_by_lap, default=0)
    for lap in range(1, simulated_laps + 1):
        lap_rows = ledger_by_lap.get(lap, [])
        if len(lap_rows) != len(cars):
            raise ValueError("V127 physical ledger must contain one row per car and lap")
        if any(row.safety_car is not decisions_by_lap[lap] for row in lap_rows):
            raise ValueError("V127 Safety Car decision was not synchronized with lap physics")

    return IncidentDrivenRaceResultV127(
        race=race,
        lap_contexts=tuple(contexts),
        incident_frames=tuple(frames),
        decisions=tuple(decisions),
        note=(
            "V127 supplies previous-lap standings, component engine health, tyre/fuel "
            "ledger and pit events to an explicit incident source and Safety Car policy. "
            "No incident trigger probability is defined. V101 executes a single explicit "
        "three-lap extension when a V127 decision requests restart_laps=3."
        ),
    )


__all__ = [
    "RaceLapContextV127",
    "IncidentObservationV127",
    "IncidentFrameV127",
    "SafetyCarPolicyContextV127",
    "SafetyCarDecisionV127",
    "SafetyCarDecisionRecordV127",
    "IncidentDrivenRaceResultV127",
    "IncidentSourceV127",
    "SafetyCarPolicyV127",
    "run_incident_driven_race_v127",
]
