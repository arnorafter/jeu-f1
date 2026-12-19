"""V87 — deterministic Safety Car field-control state machine.

This module is an isolated race-control layer. It does not alter frozen race
coefficients, scoring, car performance, or introduce a VSC. The caller supplies
completed-lap counters and cumulative race time; no track geometry is fabricated.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable, Tuple


class SCPhase(str, Enum):
    GREEN = "GREEN"
    DEPLOYED = "DEPLOYED"
    FORMING_QUEUE = "FORMING_QUEUE"
    QUEUED = "QUEUED"
    SC_IN_THIS_LAP = "SC_IN_THIS_LAP"
    RESTARTED = "RESTARTED"


@dataclass(frozen=True)
class SCCar:
    car_id: str
    completed_laps: int
    elapsed_s: float
    retired: bool = False
    progress_laps: float | None = None

    @property
    def lap_progress(self) -> float:
        return float(self.completed_laps) if self.progress_laps is None else self.progress_laps

    def validate(self) -> None:
        if not self.car_id or self.completed_laps < 0 or self.elapsed_s < 0:
            raise ValueError("Invalid Safety Car car state")
        if self.progress_laps is not None and (
            self.progress_laps < 0 or self.progress_laps > self.completed_laps + 1
            or self.progress_laps != self.progress_laps
        ):
            raise ValueError("Invalid fractional lap progress")


@dataclass(frozen=True)
class SCFrame:
    phase: SCPhase
    ordered_car_ids: Tuple[str, ...]
    leader_car_id: str | None
    queued_count: int
    total_active: int
    lapped_car_ids: Tuple[str, ...]
    released_lapped_car_ids: Tuple[str, ...]
    overtaking_allowed: bool
    lap_counted: bool
    message: str


@dataclass
class SafetyCarControllerV87:
    """Race-control state machine; every transition is explicit and replayable."""
    phase: SCPhase = SCPhase.GREEN
    released_lapped: Tuple[str, ...] = ()
    restart_leader_id: str | None = None

    @staticmethod
    def _order(cars: Iterable[SCCar]) -> tuple[SCCar, ...]:
        active = [c for c in cars if not c.retired]
        if len({c.car_id for c in active}) != len(active):
            raise ValueError("Car IDs must be unique")
        for car in active:
            car.validate()
        return tuple(sorted(active, key=lambda c: (-c.lap_progress, c.elapsed_s, c.car_id)))

    def deploy(self, cars: Iterable[SCCar]) -> SCFrame:
        ordered = self._order(cars)
        if not ordered:
            raise ValueError("Safety Car requires at least one active car")
        if self.phase not in (SCPhase.GREEN, SCPhase.RESTARTED):
            raise ValueError("Safety Car is already active")
        self.phase = SCPhase.DEPLOYED
        self.released_lapped = ()
        self.restart_leader_id = None
        return self._frame(ordered, "SAFETY CAR DEPLOYED", False)

    def form_queue(self, cars: Iterable[SCCar]) -> SCFrame:
        if self.phase not in (SCPhase.DEPLOYED, SCPhase.FORMING_QUEUE, SCPhase.QUEUED):
            raise ValueError("Queue formation requires an active Safety Car")
        ordered = self._order(cars)
        if not ordered:
            raise ValueError("No active cars")
        self.phase = SCPhase.FORMING_QUEUE
        # The field is considered queued only when all active cars are represented
        # in the authoritative order supplied by the race engine.
        self.phase = SCPhase.QUEUED
        return self._frame(ordered, "FIELD QUEUED BEHIND SAFETY CAR", False)

    def release_lapped_cars(self, cars: Iterable[SCCar], enabled: bool) -> SCFrame:
        if self.phase != SCPhase.QUEUED:
            raise ValueError("Lapped-car release requires a formed queue")
        ordered = self._order(cars)
        leader_progress = ordered[0].lap_progress
        lapped = tuple(c.car_id for c in ordered if leader_progress - c.lap_progress >= 1.0)
        if enabled:
            self.released_lapped = lapped
        else:
            self.released_lapped = ()
        return self._frame(ordered, "LAPPED CARS RELEASED" if enabled else
                           "LAPPED CARS HELD", False)

    def call_in(self, cars: Iterable[SCCar]) -> SCFrame:
        if self.phase != SCPhase.QUEUED:
            raise ValueError("Safety Car can be called in only after queue formation")
        ordered = self._order(cars)
        self.phase = SCPhase.SC_IN_THIS_LAP
        self.restart_leader_id = ordered[0].car_id
        return self._frame(ordered, "SAFETY CAR IN THIS LAP", False)

    def restart(self, cars: Iterable[SCCar]) -> SCFrame:
        if self.phase != SCPhase.SC_IN_THIS_LAP:
            raise ValueError("Restart requires the Safety Car to be called in")
        ordered = self._order(cars)
        self.phase = SCPhase.RESTARTED
        self.released_lapped = ()
        return self._frame(ordered, "GREEN FLAG — RACING RESUMES", True)

    def _frame(self, ordered: tuple[SCCar, ...], message: str,
               overtaking_allowed: bool) -> SCFrame:
        leader_progress = ordered[0].lap_progress
        lapped = tuple(c.car_id for c in ordered if leader_progress - c.lap_progress >= 1.0)
        released = tuple(cid for cid in self.released_lapped if cid in {c.car_id for c in ordered})
        queued = len(ordered) if self.phase in (SCPhase.QUEUED, SCPhase.SC_IN_THIS_LAP) else 0
        return SCFrame(
            phase=self.phase,
            ordered_car_ids=tuple(c.car_id for c in ordered),
            leader_car_id=ordered[0].car_id,
            queued_count=queued,
            total_active=len(ordered),
            lapped_car_ids=lapped,
            released_lapped_car_ids=released,
            overtaking_allowed=overtaking_allowed,
            lap_counted=self.phase not in (SCPhase.GREEN, SCPhase.RESTARTED),
            message=message,
        )


__all__ = ["SCPhase", "SCCar", "SCFrame", "SafetyCarControllerV87"]
