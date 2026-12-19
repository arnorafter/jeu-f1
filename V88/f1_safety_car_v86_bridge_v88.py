"""V88 bridge: translate authoritative V86 lap snapshots into V87 race control.

This is an integration boundary, not a track-geometry or distance model. V86
currently emits end-of-lap elapsed-time standings; V87 consumes completed laps
and cumulative elapsed time. The bridge deliberately requires a single lap
snapshot and never invents retired cars, spatial gaps, or Safety-Car pace.
"""
from __future__ import annotations
from typing import Iterable, Protocol
from f1_safety_car_control_v87 import SCCar, SCFrame, SafetyCarControllerV87

class V86Standing(Protocol):
    lap: int
    car_id: str
    elapsed_s: float

def cars_from_v86_snapshot(rows: Iterable[V86Standing]) -> tuple[SCCar, ...]:
    rows = tuple(rows)
    if not rows:
        raise ValueError("V86 snapshot cannot be empty")
    laps = {row.lap for row in rows}
    if len(laps) != 1:
        raise ValueError("V86 snapshot must contain exactly one lap")
    if next(iter(laps)) < 1:
        raise ValueError("V86 completed lap must be positive")
    ids = [row.car_id for row in rows]
    if any(not isinstance(cid, str) or not cid.strip() for cid in ids):
        raise ValueError("V86 snapshot contains an invalid car ID")
    if len(set(ids)) != len(ids):
        raise ValueError("V86 snapshot contains duplicate car IDs")
    cars = tuple(SCCar(row.car_id, row.lap, row.elapsed_s) for row in rows)
    for car in cars:
        car.validate()
    return cars

class SafetyCarV86BridgeV88:
    """Apply V87 race-control transitions to V86's authoritative lap snapshot."""
    def __init__(self, controller: SafetyCarControllerV87 | None = None):
        self.controller = controller or SafetyCarControllerV87()
    def deploy(self, rows: Iterable[V86Standing]) -> SCFrame:
        return self.controller.deploy(cars_from_v86_snapshot(rows))
    def form_queue(self, rows: Iterable[V86Standing]) -> SCFrame:
        return self.controller.form_queue(cars_from_v86_snapshot(rows))
    def call_in(self, rows: Iterable[V86Standing]) -> SCFrame:
        return self.controller.call_in(cars_from_v86_snapshot(rows))
    def restart(self, rows: Iterable[V86Standing]) -> SCFrame:
        return self.controller.restart(cars_from_v86_snapshot(rows))

__all__ = ["cars_from_v86_snapshot", "SafetyCarV86BridgeV88"]
