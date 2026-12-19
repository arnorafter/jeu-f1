"""V89 — V86/V87 Safety Car bridge with explicit lapped-car state.

V88's single-lap adapter remains unchanged. V89 accepts a field-control
snapshot whose per-car lap counters may differ, as required to identify
lapped cars. V86 must supply genuine per-car completed-lap counters before
this can represent lapping in a full race simulation.
"""
from __future__ import annotations

from typing import Iterable
from f1_safety_car_control_v87 import SCCar, SCFrame
from f1_safety_car_v86_bridge_v88 import SafetyCarV86BridgeV88, V86Standing


class SafetyCarV86BridgeV89(SafetyCarV86BridgeV88):
    """V88 lifecycle plus snapshots with individual completed-lap counters."""

    @staticmethod
    def _cars(rows: Iterable[V86Standing]) -> tuple[SCCar, ...]:
        snapshot = tuple(rows)
        if not snapshot:
            raise ValueError("V86 snapshot cannot be empty")
        ids = [row.car_id for row in snapshot]
        if any(not isinstance(cid, str) or not cid.strip() for cid in ids):
            raise ValueError("V86 snapshot contains an invalid car ID")
        if len(set(ids)) != len(ids):
            raise ValueError("V86 snapshot contains duplicate car IDs")
        cars = tuple(SCCar(row.car_id, getattr(row, "completed_laps", row.lap), row.elapsed_s, progress_laps=getattr(row, "progress_laps", None)) for row in snapshot)
        for car in cars:
            car.validate()
        return cars

    def deploy(self, rows: Iterable[V86Standing]):
        return self.controller.deploy(self._cars(rows))

    def form_queue(self, rows: Iterable[V86Standing]):
        return self.controller.form_queue(self._cars(rows))

    def call_in(self, rows: Iterable[V86Standing]):
        return self.controller.call_in(self._cars(rows))

    def restart(self, rows: Iterable[V86Standing]):
        return self.controller.restart(self._cars(rows))

    def release_lapped_cars(self, rows: Iterable[V86Standing], *, enabled: bool) -> SCFrame:
        if not isinstance(enabled, bool):
            raise TypeError("enabled must be an explicit boolean race-control decision")
        return self.controller.release_lapped_cars(self._cars(rows), enabled=enabled)


__all__ = ["SafetyCarV86BridgeV89"]
